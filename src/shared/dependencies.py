from typing import Callable

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from google.protobuf.json_format import MessageToDict

from shared.grpc.auth_client import AuthClient
from shared.exceptions import UnauthorizedError


def make_auth_dependencies(get_auth_client: Callable[[], AuthClient]):
    """
    Factory that creates (get_current_user, get_current_active_user) FastAPI
    dependency functions wired to the provided get_auth_client callable.

    Usage in a service:
        get_current_user, get_current_active_user = make_auth_dependencies(get_auth_client)
    """

    async def get_current_user(
        token: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
        auth_client: AuthClient = Depends(get_auth_client),
    ) -> dict:
        response = await auth_client.validate_token(token.credentials)
        if not response.is_valid:
            raise UnauthorizedError("Invalid authentication token")
        return MessageToDict(
            response.user,
            preserving_proto_field_name=True,
            always_print_fields_with_no_presence=True,
        )

    async def get_current_active_user(
        current_user: dict = Depends(get_current_user),
    ) -> dict:
        if not current_user.get("is_active", False):
            raise UnauthorizedError("Inactive user")
        return current_user

    return get_current_user, get_current_active_user
