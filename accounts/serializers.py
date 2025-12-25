from rest_framework import serializers
from .models import CustomUser


class UserCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = [
            "id",
            "username",
            "email",
            "role",
            "password",
        ]
        extra_kwargs = {
            "password": {"write_only": True},
            "role": {"required": False},
        }