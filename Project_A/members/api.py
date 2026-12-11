from typing import Any

from django.contrib.auth import get_user_model
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from shop.api.serializers import PurchaseSerializer
from shop.models import Purchase

from .models import Reader


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = get_user_model()
        fields = ("id", "username", "email", "password")

    def create(self, validated_data: dict[str, Any]) -> Reader:
        return get_user_model().objects.create_user(**validated_data)


class RegisterAPIView(APIView):
    """Create a reader account."""

    permission_classes = (AllowAny,)

    @extend_schema(
        request=RegisterSerializer, responses={201: RegisterSerializer}
    )
    def post(self, request: Request) -> Response:
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ProfileAPIView(APIView):
    """Return the current reader and their purchases."""

    permission_classes = (IsAuthenticated,)

    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request: Request) -> Response:
        user = request.user
        purchases = Purchase.objects.filter(customer=user).prefetch_related(
            "lines"
        )
        return Response(
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "purchases": PurchaseSerializer(purchases, many=True).data,
            }
        )
