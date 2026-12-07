from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.exceptions import NotAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken, TokenError
from ..serializers import RegisterSerializer, ProfileSerializer
from .helpers import error


@api_view(['POST'])
def register(r):
    s = RegisterSerializer(data=r.data)
    s.is_valid(raise_exception=True)
    s.save()
    return Response({'message': 'Account created!'}, status=201)


@api_view(['GET'])
def profile(r):
    if not r.user.is_authenticated:
        raise NotAuthenticated()
    return Response(ProfileSerializer(r.user).data)


@api_view(['POST'])
def logout(r):
    try:
        RefreshToken(r.data.get('refresh', '')).blacklist()
    except TokenError:
        return error('Invalid refresh token.')
    return Response(status=205)
