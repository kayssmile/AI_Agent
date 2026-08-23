"""SMTP configuration for email delivery."""

from functools import lru_cache

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class EmailSettings(BaseSettings):
    """Email transport and default sender configuration."""

    model_config = SettingsConfigDict(env_file=".env", env_prefix="EMAIL_", extra="ignore")

    smtp_host: str = "mailpit"
    smtp_port: int = 1025
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_use_tls: bool = False
    smtp_starttls: bool = False
    smtp_timeout: float = 10

    default_sender_email: str = "hello@example.test"
    default_sender_name: str = "Website Audit Team"

    @model_validator(mode="after")
    def validate_smtp_configuration(self) -> "EmailSettings":
        """Validate mutually dependent SMTP settings."""
        if self.smtp_use_tls and self.smtp_starttls:
            raise ValueError("EMAIL_SMTP_USE_TLS and EMAIL_SMTP_STARTTLS cannot both be enabled")

        if bool(self.smtp_username) != bool(self.smtp_password):
            raise ValueError("EMAIL_SMTP_USERNAME and EMAIL_SMTP_PASSWORD must either both be configured or both be empty")

        if not self.default_sender_email.strip():
            raise ValueError("EMAIL_DEFAULT_SENDER_EMAIL cannot be empty")

        return self


@lru_cache
def get_email_settings() -> EmailSettings:
    """Return cached email settings."""
    return EmailSettings()