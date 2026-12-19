from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import LoginSerializer, RegisterSerializer, UserSerializer


@extend_schema(
    tags=["Authentication"],
    summary="Register a new user",
    request=RegisterSerializer,
    responses={
        201: inline_serializer("RegisterResponse", {
            "message": serializers.CharField(),
            "user": UserSerializer(),
        }),
        400: None,
    },
    auth=[],  # no token needed
)
class RegisterView(APIView):
    permission_classes = [AllowAny]  # anyone may register, no token needed

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)  # invalid -> automatic 400 response
        user = serializer.save()
        return Response(
            {"message": "User registered successfully.", "user": UserSerializer(user).data},
            status=status.HTTP_201_CREATED,
        )


@extend_schema(
    tags=["Authentication"],
    summary="Log in and receive JWT tokens",
    request=LoginSerializer,
    responses={
        200: inline_serializer("LoginResponse", {
            "message": serializers.CharField(),
            "user": UserSerializer(),
            "access": serializers.CharField(),
            "refresh": serializers.CharField(),
        }),
        400: None,
    },
    auth=[],
)
class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)  # creates signed JWT tokens
        return Response(
            {
                "message": "Login successful.",
                "user": UserSerializer(user).data,
                "access": str(refresh.access_token),  # send this in every request
                "refresh": str(refresh),              # used to get a new access token
            }
        )
