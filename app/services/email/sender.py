"""Email delivery interfaces and SMTP implementation."""

import ssl
from dataclasses import dataclass
from email.message import EmailMessage
from email.utils import formataddr, formatdate, make_msgid
from smtplib import SMTP, SMTPRecipientsRefused, SMTP_SSL
from typing import Protocol

from app.services.email.config import EmailSettings


@dataclass(frozen=True, slots=True)
class OutgoingEmail:
    """One email prepared for delivery."""

    recipient_email: str
    subject: str
    body_html: str | None = None
    body_text: str | None = None
    sender_email: str | None = None
    sender_name: str | None = None


@dataclass(frozen=True, slots=True)
class EmailDeliveryResult:
    """Result returned by an email provider."""

    provider: str
    provider_message_id: str


class EmailSender(Protocol):
    """Interface implemented by email delivery providers."""

    def send(self, message: OutgoingEmail) -> EmailDeliveryResult:
        """Send one email."""
        ...


class SmtpEmailSender:
    """Deliver emails through an SMTP server."""

    def __init__(self, settings: EmailSettings) -> None:
        self.settings = settings

    def send(self, message: OutgoingEmail) -> EmailDeliveryResult:
        """Send one email through the configured SMTP server."""
        sender_email = message.sender_email or self.settings.default_sender_email
        sender_name = message.sender_name or self.settings.default_sender_name
        email_message = self._create_message(message, sender_email, sender_name)
        refused_recipients = self._send_message(email_message)

        if refused_recipients:
            raise SMTPRecipientsRefused(refused_recipients)

        return EmailDeliveryResult(
            provider="smtp",
            provider_message_id=str(email_message["Message-ID"]),
        )

    def _create_message(self, message: OutgoingEmail, sender_email: str, sender_name: str) -> EmailMessage:
        """Create a standard MIME email."""
        if not message.recipient_email.strip():
            raise ValueError("Recipient email cannot be empty")

        if not message.subject.strip():
            raise ValueError("Email subject cannot be empty")

        if not message.body_text and not message.body_html:
            raise ValueError("Email must contain a text or HTML body")

        email_message = EmailMessage()
        email_message["From"] = formataddr((sender_name, sender_email))
        email_message["To"] = message.recipient_email
        email_message["Date"] = formatdate(localtime=False, usegmt=True)
        email_message["Subject"] = message.subject
        email_message["Message-ID"] = make_msgid(domain="kh-web.ch")
        email_message.set_content(message.body_text or "Diese Nachricht enthält eine HTML-Version.")
        if message.body_html:
            email_message.add_alternative(
                message.body_html,
                subtype="html",
            )

        return email_message

    def _send_message(self, message: EmailMessage) -> dict[str, tuple[int, bytes]]:
        """Open an SMTP connection and deliver the message."""
        context = ssl.create_default_context()

        if self.settings.smtp_use_tls:
            with SMTP_SSL(self.settings.smtp_host, self.settings.smtp_port, timeout=self.settings.smtp_timeout, context=context) as smtp:
                self._login(smtp)
                return smtp.send_message(message)

        with SMTP(self.settings.smtp_host, self.settings.smtp_port, timeout=self.settings.smtp_timeout) as smtp:
            if self.settings.smtp_starttls:
                smtp.ehlo()
                smtp.starttls(context=context)
                smtp.ehlo()

            self._login(smtp)
            return smtp.send_message(message)

    def _login(self, smtp: SMTP | SMTP_SSL) -> None:
        """Authenticate when SMTP credentials are configured."""
        if self.settings.smtp_username and self.settings.smtp_password:
            smtp.login(self.settings.smtp_username, self.settings.smtp_password)