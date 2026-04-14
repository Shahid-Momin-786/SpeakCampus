from django.core.management.base import BaseCommand
from django.utils import timezone
from contests.models import Contest


class Command(BaseCommand):
    help = 'Close all contests whose submission deadline has passed.'

    def handle(self, *args, **options):
        now = timezone.now()
        expired = Contest.objects.filter(status='open', deadline__lt=now)
        count = expired.count()
        expired.update(status='closed')
        self.stdout.write(
            self.style.SUCCESS(f'Successfully closed {count} expired contest(s).')
        )
