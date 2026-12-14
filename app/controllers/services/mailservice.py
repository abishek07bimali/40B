"""
=============================================================
  Mail Service — sends emails using Flask-Mail
=============================================================
  - Keeps all email-sending code in ONE place.
  - Controllers call MailService.send_xxx() and do not need
    to know how SMTP works.
=============================================================
"""
from flask import current_app, render_template
from flask_mail import Message
from app import mail


class MailService:

    @staticmethod
    def send_email(subject, recipients, template, **context):
        """
        Send an HTML email built from a template in templates/emails/.
        Returns True if sent, False if something went wrong.
        """
        msg = Message(subject=subject, recipients=recipients)
        msg.html = render_template(template, **context)

        try:
            mail.send(msg)
            return True
        except Exception as error:
            current_app.logger.error(f"Email to {recipients} failed: {error}")
            return False

    @staticmethod
    def send_reset_email(email, reset_url, name=None):
        """Send the 'reset your password' email."""
        minutes = current_app.config.get("RESET_TOKEN_MAX_AGE", 1800) // 60
        return MailService.send_email(
            subject="Password Reset Request",
            recipients=[email],
            template="emails/forgot_password.html",
            reset_url=reset_url,
            name=name,
            minutes=minutes,
        )
