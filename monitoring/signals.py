import logging
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import ThreatEvent, Alert

logger = logging.getLogger(__name__)

@receiver(post_save, sender=ThreatEvent)
def create_alert_for_high_severity(sender, instance, created, **kwargs):
    if created and instance.severity in ['high', 'critical']:
        Alert.objects.create(event=instance)
        logger.info(f"AUTOMATED ALERT: High severity event detected from {instance.source_name}")