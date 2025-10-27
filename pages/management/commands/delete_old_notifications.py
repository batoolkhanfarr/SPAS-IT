from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from pages.models import Notification  
class Command(BaseCommand):
    help = 'Deletes notifications older than 30 days'

    def handle(self, *args, **kwargs):
        threshold_date = timezone.now() - timedelta(days=25)
        old_notifications = Notification.objects.filter(created_at__lt=threshold_date)
        count = old_notifications.count()
        old_notifications.delete()
        self.stdout.write(self.style.SUCCESS(f" Deleted {count} old notifications."))
