"""Database access for the website audit outreach workflow."""

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import exists, func
from sqlmodel import Session, select

from app.db.models import WebsiteAuditAiAssessment, WebsiteAuditEmailOutbox, WebsiteAuditOutreachCase, WebsiteAuditResult
from app.workflows.website_audit_outreach.schemas import WebsiteAuditOutreachEvaluation


@dataclass(frozen=True, slots=True)
class WebsiteAuditCandidate:
    """One audit result with its optional AI assessment."""

    result: WebsiteAuditResult
    assessment: WebsiteAuditAiAssessment | None


class WebsiteAuditOutreachRepository:
    """Database access for the website audit outreach workflow."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def find_pending_ids(self, limit: int | None = None) -> list[int]:
        """
        Return qualified audits without an outreach case.

        Eligible audits must:
        - contain at least one contact email
        - have contact priority hoch or mittel
        - have no existing outreach case

        If limit is None, all eligible audit IDs are returned.
        """
        existing_outreach_case = exists().where(WebsiteAuditOutreachCase.website_audit_result_id == WebsiteAuditResult.id)

        statement = (
            select(WebsiteAuditResult.id)
            .join(WebsiteAuditAiAssessment, WebsiteAuditAiAssessment.website_audit_result_id == WebsiteAuditResult.id)
            .where(
                WebsiteAuditResult.contact_emails.is_not(None),
                func.cardinality(WebsiteAuditResult.contact_emails) > 0,
                WebsiteAuditAiAssessment.kontakt_prioritaet.in_(("hoch", "mittel")),
                ~existing_outreach_case,
            )
            .order_by(WebsiteAuditResult.id)
        )

        if limit is not None:
            statement = statement.limit(limit)

        result_ids = self.session.exec(statement).all()

        return [result_id for result_id in result_ids if result_id is not None]

    def get_candidate(self, website_audit_result_id: int) -> WebsiteAuditCandidate | None:
        """Load one audit with its optional AI assessment."""
        statement = (
            select(WebsiteAuditResult, WebsiteAuditAiAssessment)
            .join(WebsiteAuditAiAssessment, WebsiteAuditAiAssessment.website_audit_result_id == WebsiteAuditResult.id, isouter=True)
            .where(WebsiteAuditResult.id == website_audit_result_id)
        )

        row = self.session.exec(statement).first()

        if row is None:
            return None

        audit_result, ai_assessment = row

        return WebsiteAuditCandidate(result=audit_result, assessment=ai_assessment)

    def create_case(self, website_audit_result_id: int, recipient_email: str, url: str) -> WebsiteAuditOutreachCase:
        """Create and claim an outreach case for evaluation."""
        outreach_case = WebsiteAuditOutreachCase(
            website_audit_result_id=website_audit_result_id, url=url, status="evaluating", recipient_email=recipient_email, attempt_count=1, claimed_at=datetime.now(timezone.utc)
        )


        self.session.add(outreach_case)
        self.session.flush()

        return outreach_case

    def mark_rejected(self, outreach_case: WebsiteAuditOutreachCase, evaluation: WebsiteAuditOutreachEvaluation, agent_name: str, agent_model: str, prompt_version: str) -> WebsiteAuditOutreachCase:
        """Mark an outreach case as rejected."""
        self._apply_evaluation(outreach_case, evaluation, agent_name, agent_model, prompt_version)

        outreach_case.status = "rejected"
        outreach_case.completed_at = datetime.now(timezone.utc)

        self.session.add(outreach_case)
        self.session.flush()

        return outreach_case

    def mark_draft_ready(self, outreach_case: WebsiteAuditOutreachCase, evaluation: WebsiteAuditOutreachEvaluation, agent_name: str, agent_model: str, prompt_version: str) -> WebsiteAuditOutreachCase:
        """Mark an outreach case as having a prepared email draft."""
        self._apply_evaluation(outreach_case, evaluation, agent_name, agent_model, prompt_version)

        outreach_case.status = "draft_ready"
        outreach_case.completed_at = datetime.now(timezone.utc)

        self.session.add(outreach_case)
        self.session.flush()

        return outreach_case

    def mark_failed(self, outreach_case: WebsiteAuditOutreachCase, error: Exception | str) -> WebsiteAuditOutreachCase:
        """Mark an outreach case as failed."""
        outreach_case.status = "failed"
        outreach_case.last_error = str(error)
        outreach_case.completed_at = datetime.now(timezone.utc)

        self.session.add(outreach_case)
        self.session.flush()

        return outreach_case

    def _apply_evaluation(self, outreach_case: WebsiteAuditOutreachCase, evaluation: WebsiteAuditOutreachEvaluation, agent_name: str, agent_model: str, prompt_version: str) -> None:
        """Store a structured agent evaluation on an outreach case."""
        outreach_case.qualified = evaluation.qualified
        outreach_case.decision_reason = evaluation.decision_reason
        outreach_case.confidence = Decimal(str(evaluation.confidence))
        outreach_case.agent_name = agent_name
        outreach_case.agent_model = agent_model
        outreach_case.prompt_version = prompt_version
        outreach_case.raw_agent_response = evaluation.model_dump(mode="json")
        outreach_case.evaluated_at = datetime.now(timezone.utc)
        outreach_case.last_error = None

    def create_email_draft(
        self, outreach_case: WebsiteAuditOutreachCase, subject: str, body_html: str, body_text: str | None, template_variables: dict[str, object], sender_email: str | None = None, sender_name: str | None = None
    ) -> WebsiteAuditEmailOutbox:
        """Create an email draft for one qualified outreach case."""
        if outreach_case.id is None:
            raise ValueError("Outreach case must be persisted before creating an email draft")

        if not outreach_case.recipient_email:
            raise ValueError("Outreach case has no recipient email")

        email_draft = WebsiteAuditEmailOutbox(
            outreach_case_id=outreach_case.id,
            status="draft",
            url = outreach_case.url,
            idempotency_key=f"website-audit:{outreach_case.website_audit_result_id}:initial-contact:v1",
            sender_email=sender_email,
            sender_name=sender_name,
            recipient_email=outreach_case.recipient_email,
            subject=subject,
            body_html=body_html,
            body_text=body_text,
            template_key="website-audit-initial-request",
            template_version="1",
            template_variables=template_variables,
        )

        self.session.add(email_draft)
        self.session.flush()

        return email_draft
