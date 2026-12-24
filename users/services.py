import requests
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken

from users.models import User

GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"
REQUEST_TIMEOUT = 10


class GoogleAuthError(Exception):
    """Ошибка при общении с Google или при проверке профиля."""


def exchange_code_for_token(code: str) -> str:
    """Шаг 1: обмен code на access_token Google."""
    try:
        response = requests.post(
            GOOGLE_TOKEN_URL,
            data={
                "code": code,
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "redirect_uri": settings.GOOGLE_REDIRECT_URI,
                "grant_type": "authorization_code",
            },
            timeout=REQUEST_TIMEOUT,
        )
    except requests.RequestException:
        raise GoogleAuthError("Не удалось связаться с Google.")

    if response.status_code != 200:
        raise GoogleAuthError("Неверный или просроченный code.")

    access_token = response.json().get("access_token")
    if not access_token:
        raise GoogleAuthError("Google не вернул access_token.")
    return access_token


def get_google_profile(access_token: str) -> dict:
    """Шаг 2: получение профиля пользователя."""
    try:
        response = requests.get(
            GOOGLE_USERINFO_URL,
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=REQUEST_TIMEOUT,
        )
    except requests.RequestException:
        raise GoogleAuthError("Не удалось получить профиль Google.")

    if response.status_code != 200:
        raise GoogleAuthError("Не удалось получить профиль Google.")

    profile = response.json()
    if not profile.get("email"):
        raise GoogleAuthError("В профиле Google нет email.")
    if not profile.get("verified_email", False):
        raise GoogleAuthError("Email в Google не подтверждён.")
    return profile


def get_or_create_user(profile: dict) -> tuple[User, bool]:
    """Шаг 3: поиск по email или создание студента."""
    email = User.objects.normalize_email(profile["email"])
    user = User.objects.filter(email__iexact=email).first()
    if user:
        return user, False

    user = User.objects.create_user(
        email=email,
        password=None,
        username=profile.get("name"),
        first_name=profile.get("given_name", ""),
        last_name=profile.get("family_name", ""),
        role=User.Role.STUDENT,
    )
    return user, True


def generate_tokens(user: User) -> dict:
    """Шаг 4: пара токенов SimpleJWT."""
    refresh = RefreshToken.for_user(user)
    return {"access": str(refresh.access_token), "refresh": str(refresh)}


def google_login(code: str) -> dict:
    google_access_token = exchange_code_for_token(code)
    profile = get_google_profile(google_access_token)
    user, is_new_user = get_or_create_user(profile)

    if not user.is_active:
        raise GoogleAuthError("Аккаунт отключён.")

    return {
        **generate_tokens(user),
        "is_new_user": is_new_user,
        "user": {"id": user.id, "email": user.email, "role": user.role},
    }