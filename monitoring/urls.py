from django.urls import path
from .views import ThreatEventIngestView, AlertListView, AlertStatusUpdateView

urlpatterns = [
    path('event', ThreatEventIngestView.as_view()),
    path('alerts', AlertListView.as_view()),
    path('alerts/<int:id>', AlertStatusUpdateView.as_view()),
]