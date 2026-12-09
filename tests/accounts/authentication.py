from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, AuthenticationFailed
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User


def get_tokens_for_user(user: User) -> dict:
    refresh = RefreshToken()
    refresh['user_id'] = user.user_id
    refresh['user_code'] = user.user_code
    refresh['role'] = user.role
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


class CustomJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        user_id = validated_token.get('user_id')
        if not user_id:
            raise InvalidToken('Token không chứa thông tin định danh người dùng.')

        user = User.objects.filter(user_id=user_id).first()
        if not user:
            raise AuthenticationFailed('Không tìm thấy tài khoản.')
        if not user.is_active:
            raise AuthenticationFailed('Tài khoản của bạn hiện đang tạm khóa.')
        return user