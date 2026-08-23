"""Tool for sending prepared website audit emails."""

import json
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlmodel import Session, select

from app.agent.tools.base import AgentTool, ToolContext, ToolResult
from app.db.models import WebsiteAuditEmailOutbox, WebsiteAuditOutreachCase
from app.db.session import engine
from app.services.email import OutgoingEmail, SmtpEmailSender, get_email_settings


class SendWebsiteAuditEmailInput(BaseModel):
    """Input for sending one email or all existing drafts."""

    model_config = ConfigDict(extra="forbid")

    email_outbox_id: int | None = Field(default=None, ge=1, description="ID of one prepared email.")
    send_all_drafts: bool = Field(default=False, description="Explicitly send every email with status draft.")

    @model_validator(mode="after")
    def validate_selection(self) -> "SendWebsiteAuditEmailInput":
        """Require exactly one sending mode."""
        if self.email_outbox_id is None and not self.send_all_drafts:
            raise ValueError("Provide email_outbox_id or set send_all_drafts=true")

        if self.email_outbox_id is not None and self.send_all_drafts:
            raise ValueError("Use either email_outbox_id or send_all_drafts, not both")

        return self


def send_website_audit_email(input_data: BaseModel, context: ToolContext) -> ToolResult:
    """Send one prepared email or all existing drafts."""
    if not isinstance(input_data, SendWebsiteAuditEmailInput):
        raise TypeError("Expected SendWebsiteAuditEmailInput")

    if input_data.email_outbox_id is not None:
        result = {
            "mode": "single",
            **_send_one_email(input_data.email_outbox_id),
        }
    else:
        result = _send_all_draft_emails()

    return ToolResult(
        content=json.dumps(result, ensure_ascii=False),
        data=result,
    )


def _send_all_draft_emails() -> dict[str, Any]:
    """Send every email that currently has status draft."""
    with Session(engine) as session:
        statement = select(WebsiteAuditEmailOutbox.id).where(WebsiteAuditEmailOutbox.status == "draft").order_by(WebsiteAuditEmailOutbox.id)
        email_ids = [email_id for email_id in session.exec(statement).all() if email_id is not None]

    sent_emails: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []

    for email_id in email_ids:
        try:
            sent_emails.append(_send_one_email(email_id))
        except Exception as error:
            errors.append(
                {
                    "email_outbox_id": email_id,
                    "error": str(error),
                }
            )

    return {
        "mode": "all_drafts",
        "selected": len(email_ids),
        "sent": len(sent_emails),
        "failed": len(errors),
        "emails": sent_emails,
        "errors": errors,
    }


def _send_one_email(email_outbox_id: int) -> dict[str, Any]:
    """Claim and send exactly one outbox email."""
    settings = get_email_settings()
    sender = SmtpEmailSender(settings)

    with Session(engine) as session:
        statement = select(WebsiteAuditEmailOutbox).where(WebsiteAuditEmailOutbox.id == email_outbox_id).with_for_update()
        outbox = session.exec(statement).one_or_none()

        if outbox is None:
            raise ValueError(f"Email outbox entry not found: {email_outbox_id}")

        if outbox.status == "sent":
            return {
                "email_outbox_id": outbox.id,
                "outreach_case_id": outbox.outreach_case_id,
                "recipient_email": outbox.recipient_email,
                "status": "already_sent",
                "provider": outbox.provider,
                "provider_message_id": outbox.provider_message_id,
            }

        sendable_statuses = {"draft", "pending_approval", "ready_to_send", "failed"}

        if outbox.status not in sendable_statuses:
            raise ValueError(f"Email cannot be sent while its status is {outbox.status}")

        outreach_case = session.get(WebsiteAuditOutreachCase, outbox.outreach_case_id)

        if outreach_case is None:
            raise ValueError(f"Outreach case not found: {outbox.outreach_case_id}")

        sender_email = outbox.sender_email or settings.default_sender_email
        sender_name = outbox.sender_name or settings.default_sender_name

        message = OutgoingEmail(
            recipient_email=outbox.recipient_email,
            subject=outbox.subject,
            body_text=outbox.body_text,
            body_html=outbox.body_html,
            sender_email=sender_email,
            sender_name=sender_name,
        )

        now = datetime.now(timezone.utc)

        outbox.status = "sending"
        outbox.sender_email = sender_email
        outbox.sender_name = sender_name
        outbox.send_attempt_count += 1
        outbox.claimed_at = now
        outbox.approved_at = outbox.approved_at or now
        outbox.last_error = None

        outreach_case.status = "sending"
        outreach_case.completed_at = None
        outreach_case.last_error = None

        session.add(outbox)
        session.add(outreach_case)
        session.commit()

        try:
            delivery = sender.send(message)
        except Exception as error:
            session.rollback()

            failed_outbox = session.get(WebsiteAuditEmailOutbox, email_outbox_id)

            if failed_outbox is not None:
                failed_outbox.status = "failed"
                failed_outbox.last_error = str(error)
                session.add(failed_outbox)

                failed_case = session.get(WebsiteAuditOutreachCase, failed_outbox.outreach_case_id)

                if failed_case is not None:
                    failed_case.status = "failed"
                    failed_case.last_error = str(error)
                    failed_case.completed_at = datetime.now(timezone.utc)
                    session.add(failed_case)

                session.commit()

            raise RuntimeError(f"Email {email_outbox_id} could not be sent: {error}") from error

        sent_at = datetime.now(timezone.utc)
        sent_outbox = session.get(WebsiteAuditEmailOutbox, email_outbox_id)

        if sent_outbox is None:
            raise RuntimeError(f"Email outbox entry disappeared during delivery: {email_outbox_id}")

        sent_case = session.get(WebsiteAuditOutreachCase, sent_outbox.outreach_case_id)

        sent_outbox.status = "sent"
        sent_outbox.provider = delivery.provider
        sent_outbox.provider_message_id = delivery.provider_message_id
        sent_outbox.sent_at = sent_at
        sent_outbox.last_error = None
        session.add(sent_outbox)

        if sent_case is not None:
            sent_case.status = "sent"
            sent_case.completed_at = sent_at
            sent_case.last_error = None
            session.add(sent_case)

        session.commit()

        return {
            "email_outbox_id": sent_outbox.id,
            "outreach_case_id": sent_outbox.outreach_case_id,
            "recipient_email": sent_outbox.recipient_email,
            "status": "sent",
            "provider": sent_outbox.provider,
            "provider_message_id": sent_outbox.provider_message_id,
        }


SEND_WEBSITE_AUDIT_EMAIL_TOOL = AgentTool(
    name="send_website_audit_email",
    description="Send one existing website audit email by email_outbox_id, or explicitly send all emails with status draft.",
    input_schema=SendWebsiteAuditEmailInput,
    handler=send_website_audit_email,
    requires_approval=True,
    is_mutating=True,
)