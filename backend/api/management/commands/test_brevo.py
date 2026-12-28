from django.conf import settings
from django.core.mail import EmailMessage
from django.core.management.base import BaseCommand, CommandError

from api.brevo import BrevoBackend, Rejected


class Command(BaseCommand):
    help = "Submit one non-OTP test message to the configured Brevo sender only."

    def handle(self, **options):
        message = EmailMessage("AlgoSys AI email check",
                               "This is a transactional email configuration check. No action is required.",
                               to=[settings.BREVO_SENDER_EMAIL], connection=BrevoBackend())
        try:
            if message.send() != 1:
                raise Rejected()
        except Rejected:
            raise CommandError("Test submission rejected or configuration incomplete.") from None
        except Exception:
            raise CommandError("Delivery uncertain. Check Brevo before retrying.") from None
        self.stdout.write("Brevo accepted one email. Inbox delivery is unconfirmed.")
