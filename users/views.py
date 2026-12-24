from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from users.permissions import IsTeacherOrReadOnly
from users.services import GoogleAuthError, google_login


class GoogleAuthSerializer(serializers.Serializer):
    code = serializers.CharField()


class GoogleAuthAPIView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = GoogleAuthSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            result = google_login(serializer.validated_data["code"])
        except GoogleAuthError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(result, status=status.HTTP_200_OK)


class LessonSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    description = serializers.CharField(required=False, allow_blank=True)


class LessonsAPIView(APIView):
    permission_classes = [IsTeacherOrReadOnly]

    def get(self, request):
        lessons = [{"id": 1, "title": "Введение в Python", "description": "Тестовый урок"}]
        return Response(lessons)

    def post(self, request):
        serializer = LessonSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_201_CREATED)
