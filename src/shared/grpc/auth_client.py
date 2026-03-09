import logging

import grpc
from contracts.gen import auth_pb2, auth_pb2_grpc

logger = logging.getLogger(__name__)


class AuthClient:
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self.channel = None
        self.stub = None

    async def connect(self):
        if self.channel is None:
            self.channel = grpc.aio.insecure_channel(f"{self.host}:{self.port}")
            self.stub = auth_pb2_grpc.AuthServiceStub(self.channel)

    async def close(self):
        if self.channel:
            await self.channel.close()

    async def validate_token(self, token: str) -> auth_pb2.ValidateResponse:
        try:
            request = auth_pb2.ValidateRequest(token=token)
            return await self.stub.ValidateToken(request)
        except grpc.RpcError as e:
            logger.error(f"gRPC error during token validation: {e.code()} - {e.details()}")
            return auth_pb2.ValidateResponse(is_valid=False)
