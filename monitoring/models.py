from django.db import models

# Create your models here.

SEVERITY_CHOICES = (
    ("low", "Low"),
    ("medium", "Medium"),
    ("high", "High"),
    ("critical", "Critical"),
)
EVENT_TYPE_CHOICES = (
    ("intrusion", "Intrusion"),
    ("malware", "Malware"),
    ("anomaly", "Anomaly"),
)
ALERT_STATUS_CHOICES = (
    ("open", "Open"),
    ("acknowledged", "Acknowledged"),
    ("resolved", "Resolved"),
)

class ThreatEvent(models.Model):
    source_name = models.CharField(max_length=100)
    event_type = models.CharField(max_length=20, choices=EVENT_TYPE_CHOICES)
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES)
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["severity"]),
            models.Index(fields=["timestamp"]),
        ]

    def __str__(self):
        return f"{self.source_name} - {self.severity}"


class Alert(models.Model):
    event = models.ForeignKey(
        ThreatEvent,
        on_delete=models.CASCADE,
        related_name="alerts"
    )
    status = models.CharField(
        max_length=20,
        choices=ALERT_STATUS_CHOICES,
        default="open"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return f"Alert({self.event.id}) - {self.status}"