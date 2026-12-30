from django.core.management.base import BaseCommand

from store.emails import process_outbox, smtp_configured


class Command(BaseCommand):
    help = 'Retry queued/failed email outbox rows (honest no-op without SMTP)'

    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=50)

    def handle(self, *args, **opts):
        counts = process_outbox(limit=max(1, min(opts['limit'], 500)))
        self.stdout.write(
            f"smtp_configured={smtp_configured()} sent={counts['sent']} "
            f"failed={counts['failed']} skipped_no_smtp={counts['skipped_no_smtp']} "
            f"not_due={counts['not_due']}")
