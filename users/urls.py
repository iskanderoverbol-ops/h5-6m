from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from users.views import GoogleAuthAPIView, LessonsAPIView

urlpatterns = [
    path("auth/jwt/create/", TokenObtainPairView.as_view(), name="jwt-create"),
    path("auth/jwt/refresh/", TokenRefreshView.as_view(), name="jwt-refresh"),
    path("auth/google/", GoogleAuthAPIView.as_view(), name="google-auth"),
    path("lessons/", LessonsAPIView.as_view(), name="lessons"),
]