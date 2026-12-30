"""Email outbox: queue first, send second, retry with backoff.

Honesty rule: with no SMTP configured rows stay 'queued_no_smtp' — we never
claim an email was sent. After a successful send the body is redacted (it
may contain password-reset links / order details); a redacted row can no
longer be resent.
"""
from datetime import timedelta

from django.conf import settings as dj
from django.core.mail import send_mail
from django.utils import timezone

from .models import EmailOutbox

MAX_ATTEMPTS = 5
REDACTED = '[sent — body redacted]'


def smtp_configured():
    return bool(getattr(dj, 'EMAIL_HOST', ''))


def queue_email(to, subject, body):
    return EmailOutbox.objects.create(
        to_email=to, subject=subject[:200], body=body,
        status='queued' if smtp_configured() else 'queued_no_smtp')


def attempt_send(row):
    """Try to send one outbox row now. Returns the row (status updated)."""
    if row.status == 'sent':
        return row
    if not smtp_configured():
        if row.status != 'queued_no_smtp':
            row.status = 'queued_no_smtp'
            row.save(update_fields=['status'])
        return row
    if not row.body or row.body == REDACTED:
        row.status = 'failed'
        row.last_error = 'body redacted/empty — cannot resend'
        row.save(update_fields=['status', 'last_error'])
        return row
    row.attempts += 1
    try:
        send_mail(row.subject, row.body, dj.DEFAULT_FROM_EMAIL, [row.to_email],
                  fail_silently=False)
    except Exception as exc:  # SMTP errors must never break checkout/reset
        row.status = 'failed'
        row.last_error = str(exc)[:300]
        backoff = min(60, 2 ** row.attempts)
        row.next_attempt_at = timezone.now() + timedelta(minutes=backoff)
        row.save(update_fields=['status', 'attempts', 'last_error', 'next_attempt_at'])
        return row
    row.status = 'sent'
    row.sent_at = timezone.now()
    row.body = REDACTED
    row.last_error = ''
    row.next_attempt_at = None
    row.save(update_fields=['status', 'attempts', 'sent_at', 'body',
                            'last_error', 'next_attempt_at'])
    return row


def send_outbox(to, subject, body):
    """Queue + immediate attempt (password reset path)."""
    return attempt_send(queue_email(to, subject, body))


def process_outbox(limit=50):
    """Retry due rows. Returns counts; safe to run from cron/command."""
    now = timezone.now()
    rows = (EmailOutbox.objects
            .filter(status__in=['queued', 'failed', 'queued_no_smtp'],
                    attempts__lt=MAX_ATTEMPTS)
            .exclude(subject='newsletter-subscribe')
            .order_by('id')[:limit])
    counts = {'sent': 0, 'failed': 0, 'skipped_no_smtp': 0, 'not_due': 0}
    for row in rows:
        if row.next_attempt_at and row.next_attempt_at > now and row.status == 'failed':
            counts['not_due'] += 1
            continue
        attempt_send(row)
        if row.status == 'sent':
            counts['sent'] += 1
        elif row.status == 'queued_no_smtp':
            counts['skipped_no_smtp'] += 1
        else:
            counts['failed'] += 1
    return counts
