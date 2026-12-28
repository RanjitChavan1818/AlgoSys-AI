from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.exceptions import AuthenticationFailed
from .models import User


def check_version(user, token):
    if not user or user.pending or not user.is_active or token.get("version", 0) != user.auth_version:
        raise AuthenticationFailed("Please sign in again.")


class VersionedAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        user = super().get_user(validated_token)
        check_version(user, validated_token)
        return user


class VersionedRefresh(TokenRefreshSerializer):
    def validate(self, attrs):
        token = self.token_class(attrs["refresh"])
        check_version(User.objects.filter(pk=token.get("user_id")).first(), token)
        return super().validate(attrs)
