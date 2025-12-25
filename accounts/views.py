from django.shortcuts import render

from .permissions import IsAdminPerm

# Create your views here.
from .models import CustomUser
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db import transaction
from .serializers import UserCreateSerializer
from django.contrib.auth import authenticate
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
import logging

logger = logging.getLogger(__name__)


class LoginView(APIView):
    permission_classes = [] 

    def post(self, request):
        try:
            username = request.data.get('username')
            password = request.data.get('password')
            
            if not all([username, password]):
                response = {
                    "success": False,
                    "message": "Username and password is required"
                }
                return Response(response, status=400)

            user = authenticate(username=username, password=password)
            
            if not user:
                logger.warning(f"Failed login attempt for username: {username}")
                response = {
                    "success": False,
                    "message": "Invalid Username or password"
                }
                return Response(response, status=400)

            refresh = RefreshToken.for_user(user)
            logger.info(f"User {username} logged in successfully.")

            response = {
                "success": True,
                "message": "Login successful",
                "tokens": {
                    "refresh": str(refresh),
                    "access": str(refresh.access_token),
                },
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "role": user.role,
                }
            }
            return Response(response, status=200)
            
        except Exception as e:
            logger.error(f"Unexpected error during login for user {username if 'username' in locals() else 'unknown'}: {str(e)}")
            response = {
                "success": False,
                "message": "An internal server error occurred. Please try again later."
            }
            return Response(response, status=500)


class UserView(APIView):
    permission_classes = [IsAuthenticated, IsAdminPerm]
    
    def post(self, request):
        try:
            data = request.data
            username = data.get("username")
            email = data.get("email")
            password = data.get("password")
            role = data.get("role", "analyst")
            
            if not all([username, email, password]):
                response = {
                    "success": False,
                    "message": "Required fields are missing",
                }
                return Response(response, status=400)
            
            if role == "admin" and not request.user.is_superuser:
                response = {
                    "success": False,
                    "message": "Only superuser can create admin users"
                }
                return Response(response, status=403)
            
            if CustomUser.objects.filter(email=email).exists():
                response = {
                    "success": False,
                    "message": "Email already exists"
                }
                return Response(response, status=400)
            
            with transaction.atomic():
                instance = CustomUser.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    role=role
                )
                serializer = UserCreateSerializer(instance).data
                response = {
                    "success": True,
                    "message": "User created successfully",
                    "data": serializer
                }
                return Response(response, status=200)
        except Exception as e:
            return Response({
                "success": False,
                "message": "Internal server error"
            }, status=500)

