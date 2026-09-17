"""Execution of the website audit outreach workflow."""

from collections.abc import  Mapping, Callable
from typing import Any, Literal

from sqlmodel import Session

from app.db.models import WebsiteAuditOutreachCase
from app.services.email.renderer import render_email_template
from app.services.email.helpers import html_to_plain_text
from app.workflows.website_audit_outreach.repository import WebsiteAuditCandidate, WebsiteAuditOutreachRepository
from app.workflows.website_audit_outreach.schemas import WebsiteAuditOutreachEvaluation

EvaluationHandler = Callable[[WebsiteAuditCandidate], WebsiteAuditOutreachEvaluation]
ProcessingResult = Literal["drafts_created", "rejected"]


class WebsiteAuditOutreachWorkflow:
    """Process pending website audits and prepare email drafts."""

    def __init__(self, session: Session, evaluator: EvaluationHandler, evaluation_metadata: Mapping[str, str]) -> None:
        self.session = session
        self.repository = WebsiteAuditOutreachRepository(session)
        self.evaluator = evaluator
        self.evaluation_metadata = evaluation_metadata

    def run(self, limit: int | None = None) -> dict[str, Any]:
        """Process all or a limited number of pending audits."""
        candidate_ids = self.repository.find_pending_ids(limit=limit)

        summary: dict[str, Any] = {
            "limit": limit,
            "selected": len(candidate_ids),
            "processed": 0,
            "drafts_created": 0,
            "rejected": 0,
            "failed": 0,
            "errors": [],
        }

        for candidate_id in candidate_ids:
            try:
                result = self._process_one(candidate_id)
                summary[result] += 1
            except Exception as error:
                summary["failed"] += 1
                summary["errors"].append(f"Audit {candidate_id}: {error}")
            finally:
                summary["processed"] += 1

        return summary

    def _process_one(self, candidate_id: int) -> ProcessingResult:
        """Process exactly one website audit."""
        outreach_case_id: int | None = None

        try:
            candidate = self.repository.get_candidate(candidate_id)

            if candidate is None:
                raise ValueError(f"Website audit not found: {candidate_id}")

            recipient_email = self._get_recipient_email(candidate)
            outreach_case = self.repository.create_case(candidate_id, recipient_email, candidate.result.url)

            if outreach_case.id is None:
                raise RuntimeError("Outreach case did not receive an ID")

            outreach_case_id = outreach_case.id
            self.session.commit()

            self.session.refresh(candidate.result)

            if candidate.assessment is not None:
                self.session.refresh(candidate.assessment)

            evaluation = self.evaluator(candidate)

            if not evaluation.qualified:
                self.repository.mark_rejected(
                    outreach_case=outreach_case,
                    evaluation=evaluation,
                    agent_name=self.evaluation_metadata["agent_name"],
                    agent_model=self.evaluation_metadata["agent_model"],
                    prompt_version="2",
                )
                self.session.commit()
                return "rejected"

            if not evaluation.subject:
                raise ValueError("Qualified evaluation has no email subject")

            template_variables = self._build_template_variables(evaluation, candidate.result.url)
            body_html = render_email_template("website-audit-initial-request", template_variables)
            body_text = html_to_plain_text(body_html)

            self.repository.create_email_draft(
                outreach_case=outreach_case,
                subject=evaluation.subject,
                body_html=body_html,
                template_variables=template_variables,
                body_text=body_text,
            )

            self.repository.mark_draft_ready(
                outreach_case=outreach_case,
                evaluation=evaluation,
                agent_name=self.evaluation_metadata["agent_name"],
                agent_model=self.evaluation_metadata["agent_model"],
                prompt_version="1",
            )

            self.session.commit()
            return "drafts_created"

        except Exception as error:
            self.session.rollback()

            if outreach_case_id is not None:
                outreach_case = self.session.get(WebsiteAuditOutreachCase, outreach_case_id)

                if outreach_case is not None:
                    self.repository.mark_failed(outreach_case, error)
                    self.session.commit()

            raise

    @staticmethod
    def _get_recipient_email(candidate: WebsiteAuditCandidate) -> str:
        """Return the first non-empty contact email."""
        for email in candidate.result.contact_emails or []:
            normalized_email = email.strip()

            if normalized_email:
                return normalized_email

        raise ValueError("Website audit has no usable contact email")

    @staticmethod
    def _build_template_variables(evaluation: WebsiteAuditOutreachEvaluation, url: str) -> dict[str, object]:
        """Return the agent-generated email content."""
        return {
            "greeting": evaluation.greeting,
            "introduction": evaluation.introduction,
            "primary_finding": evaluation.primary_finding,
            "recommendation": evaluation.recommendation,
            "call_to_action": evaluation.call_to_action,
            "url": url,
        }