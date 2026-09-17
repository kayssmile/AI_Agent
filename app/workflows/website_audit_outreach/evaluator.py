"""Agent-based evaluation of one website audit candidate."""

import json

from app.agent.messages import ChatMessage
from app.agent.runtime import AgentRuntime
from app.workflows.website_audit_outreach.repository import WebsiteAuditCandidate
from app.workflows.website_audit_outreach.schemas import WebsiteAuditOutreachEvaluation

from app.agent.callbacks import AgentCallbacks

AUDIT_FIELDS = {
    "id",
    "url",
    "normalized_url",
    "source",
    "branche",
    "ort",
    "http_status",
    "scrape_error",
    "lh_error",
    "performance_score",
    "accessibility_score",
    "best_practices_score",
    "seo_score",
    "fcp_ms",
    "lcp_ms",
    "tbt_ms",
    "cls",
    "speed_index_ms",
    "total_requests",
    "total_bytes",
    "html_title",
    "meta_description",
    "h1",
    "contact_emails",
    "contact_phones",
    "copyright_year",
    "cms_detected",
    "https_ok",
    "mobile_ok",
    "title_ok",
    "meta_description_ok",
    "robots_ok",
    "image_alt_ok",
    "crawlable_ok",
    "audit_score",
    "audit_grade",
    "priority",
    "findings",
    "recommendations",
}

ASSESSMENT_FIELDS = {
    "staerken",
    "schwaechen",
    "top_3_massnahmen",
    "empfehlung",
    "kontakt_prioritaet",
    "kontakt_begruendung",
}


class WebsiteAuditEvaluator:
    """Evaluate one website audit through the configured agent runtime."""
    AGENT_KEY = "website-audit-evaluator"

    def __init__(self, runtime: AgentRuntime) -> None:
        self.runtime = runtime

    def evaluate(self, candidate: WebsiteAuditCandidate) -> WebsiteAuditOutreachEvaluation:
        """Return a structured outreach evaluation for one candidate."""
        payload = {
            "website_audit": candidate.result.model_dump(mode="json", include=AUDIT_FIELDS),
            "ai_assessment": (
                candidate.assessment.model_dump(mode="json", include=ASSESSMENT_FIELDS)
                if candidate.assessment is not None
                else None
            ),
        }

        message = ChatMessage(
            role="user",
            content="Bewerte die folgenden Website-Audit-Daten:\n" + json.dumps(payload, ensure_ascii=False),
        )

        website_audit_result_id = candidate.result.id

        if website_audit_result_id is None:
            raise ValueError(
                "Website audit must have an ID before evaluation"
            )

        callbacks = AgentCallbacks(
            metadata={
                "website_audit_result_id": website_audit_result_id,
            }
        )

        result = self.runtime.run(
            agent_key=self.AGENT_KEY,
            messages=[message],
            callbacks=callbacks,
        )

        if not isinstance(result, WebsiteAuditOutreachEvaluation):
            raise TypeError(
                f"Expected WebsiteAuditOutreachEvaluation, received {type(result).__name__}"
            )

        return result