from django.shortcuts import render

# Create your views here.

import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import ThreatEvent, Alert
from .serializers import ThreatEventSerializer, AlertSerializer
from accounts.permissions import IsAdminOrReadOnly, IsAdminPerm
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q

logger = logging.getLogger(__name__)


class ThreatEventIngestView(APIView):
    permission_classes = [IsAdminPerm]

    def post(self, request):
        try:
            data = request.data
            source_name = data.get("source_name")
            event_type = data.get("event_type")
            severity = data.get("severity")
            description = data.get("description")
            
            if not all([source_name, event_type, severity, description]):
                response = {
                    "success": False,
                    "message": "All the mandatory fields are required"
                }
                return Response(response, status=400)
            
            if event_type not in ["intrusion", "malware", "anomaly"]:
                response = {
                    "success": False,
                    "message": "Invalid event type"
                }
                return Response(response, status=400)
            
            instance = ThreatEvent.objects.create(
                source_name=source_name,
                event_type=event_type,
                severity=severity,
                description=description
            )
            serializer = ThreatEventSerializer(instance)
            logger.info(f"Critical Action: Event Ingested by {request.user.username}")
            response = {
                "success": True,
                "message": "Threat event created successfully",
                "data": serializer.data
            }
            return Response(response, status=201)
        
        except Exception as e:
            logger.error(f"Ingestion Error: {str(e)}")
            return Response({"success": False, "message": "Internal error"}, status=500)


class AlertListView(APIView):
    permission_classes = [IsAdminOrReadOnly]

    def get(self, request):
        try:
            query_filter = Q()
            if severity := request.GET.get('severity'):
                query_filter &= Q(event__severity__iexact=severity)
                
            if status := request.GET.get('status'):
                query_filter &= Q(status__iexact=status)
            
            queryset = Alert.objects.filter(query_filter).select_related('event')
            paginator = PageNumberPagination()
            page = paginator.paginate_queryset(queryset, request)
            
            if page is not None:
                serializer = AlertSerializer(page, many=True)
                response = paginator.get_paginated_response(serializer.data)
                
                response.data['success'] = True
                response.data['message'] = "Alerts list retrieved successfully"
                return response

            serializer = AlertSerializer(queryset, many=True)
            return Response({
                "success": True,
                "message": "Alerts list retrieved successfully",
                "results": serializer.data
            }, status=200)
        except Exception as e:
            logger.error(f"List Error: {str(e)}")
            response = {
                "success": False,
                "message": "An internal server error occurred. Please try again later."
            }
            return Response(response, status=500)


class AlertStatusUpdateView(APIView):
    permission_classes = [IsAdminPerm]

    def patch(self, request, id):
        try:
            if not id:
                response = {
                    "success": False,
                    "message": "Alert Id is required"
                }
                return Response(response, status=400)
            
            instance = Alert.objects.get(pk=id)
            
            status = request.data.get("status")
            if status not in ["open", "acknowledged", "resolved"]:
                response = {
                    "success": False,
                    "message": "Invalid status"
                }
                return Response(response, status=400)
            
            if instance.status == status:
                response = {
                    "success": False,
                    "message": f"Alert is already in '{status}' status"
                }
                return Response(response, status=400)
            
            if instance.status == "acknowledged" and status == "open":
                response = {
                    "success": False,
                    "message": "Cannot revert acknowledged alert to open"
                }
                return Response(response, status=400)
            
            if instance.status == "resolved":
                response = {
                    "success": False,
                    "message": "Resolved alerts cannot be updated"
                }
                return Response(response, status=400)
            
            instance.status=status
            instance.save()

            logger.info(f"Critical Action: Alert {id} status updated to '{status}' by Admin {request.user.username}")
            serializer = AlertSerializer(instance, partial=True)
            response = {
                "success": True,
                "message": "Alert status updated successfully",
                "data": serializer.data
            }
            return Response(response, status=200)
    
        except Alert.DoesNotExist:
            response = {
                "success": False,
                "message": "Alert not found"
            }
            return Response(response, status=400)
        except Exception as e:
            logger.error(f"List Error: {str(e)}")
            response = {
                "success": False,
                "message": "An internal server error occurred. Please try again later."
            }
            return Response(response, status=500)