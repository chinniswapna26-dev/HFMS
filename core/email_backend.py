import requests

from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend


class BrevoEmailBackend(BaseEmailBackend):

    def send_messages(self, email_messages):

        if not email_messages:
            return 0

        sent_count = 0

        url = "https://api.brevo.com/v3/smtp/email"

        headers = {
            "accept": "application/json",
            "api-key": settings.BREVO_API_KEY,
            "content-type": "application/json",
        }

        for message in email_messages:

            if not message.to:
                continue

            payload = {
                "sender": {
                    "name": settings.BREVO_SENDER_NAME,
                    "email": settings.BREVO_SENDER_EMAIL,
                },
                "to": [
                    {"email": email}
                    for email in message.to
                ],
                "subject": message.subject,
                "textContent": message.body,
            }

            for alternative in getattr(
                message, "alternatives", []
            ):
                content, mimetype = alternative

                if mimetype == "text/html":
                    payload["htmlContent"] = content

            try:
                response = requests.post(
                    url,
                    headers=headers,
                    json=payload,
                    timeout=30,
                )

                response.raise_for_status()
                sent_count += 1

            except requests.RequestException:
                if not self.fail_silently:
                    raise

        return sent_count