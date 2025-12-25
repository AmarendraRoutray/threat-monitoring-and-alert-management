from rest_framework import serializers
from .models import ThreatEvent, Alert

class ThreatEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = ThreatEvent
        fields = '__all__'

class AlertSerializer(serializers.ModelSerializer):
    event_details = ThreatEventSerializer(source='event', read_only=True)

    class Meta:
        model = Alert
        fields = ['id', 'status', 'created_at', 'event', 'event_details']
        read_only_fields = ['event', 'created_at']