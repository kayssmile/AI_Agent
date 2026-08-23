"""Schemas used by the website audit outreach workflow."""

from pydantic import BaseModel, ConfigDict, Field, model_validator


class WebsiteAuditOutreachEvaluation(BaseModel):
    """Evaluation returned by the agent for one website audit."""

    model_config = ConfigDict(extra="forbid")

    qualified: bool

    decision_reason: str = Field(min_length=1, description=("Reason why outreach should or should not be prepared."))

    confidence: float = Field(ge=0, le=1, description="Confidence in the qualification decision.")

    subject: str | None
    greeting: str | None
    introduction: str | None
    primary_finding: str | None
    recommendation: str | None
    call_to_action: str | None

    @model_validator(mode="after")
    def validate_email_content(self) -> "WebsiteAuditOutreachEvaluation":
        email_fields = ("subject", "greeting", "introduction", "primary_finding", "recommendation", "call_to_action")

        if self.qualified:
            missing_fields = [field_name for field_name in email_fields if not getattr(self, field_name)]

            if missing_fields:
                raise ValueError("Qualified evaluation is missing email fields: " + ", ".join(missing_fields))

            return self

        populated_fields = [field_name for field_name in email_fields if getattr(self, field_name) is not None]

        if populated_fields:
            raise ValueError("Rejected evaluation must not contain email fields: " + ", ".join(populated_fields))

        return self
