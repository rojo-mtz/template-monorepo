import logging
from typing import Annotated

from clerk_backend_api import AuthenticateRequestOptions, Clerk, RequestState
from clerk_backend_api.security.types import (
	APIKeyMachineAuthObject,
	OAuthMachineAuthObject,
	SessionAuthObjectV1,
	SessionAuthObjectV2,
)
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

clerk = Clerk(bearer_auth=settings.CLERK_SECRET_KEY)


async def get_clerk_client():
	async with Clerk(bearer_auth=settings.CLERK_SECRET_KEY) as client:
		yield client


security = HTTPBearer()


async def assert_signed_in(
	request: Request,
	_credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
	clerk: Annotated[Clerk, Depends(get_clerk_client)],
) -> RequestState:
	request_state = clerk.authenticate_request(request, AuthenticateRequestOptions())
	logger.info(request_state)

	if not request_state.is_signed_in:
		raise HTTPException(status_code=401, detail='Unauthorized')

	logger.info('User is signed in')

	return request_state


async def get_current_user_id(
	request: Request,
	_credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
	clerk: Annotated[Clerk, Depends(get_clerk_client)],
) -> str:
	request_state = clerk.authenticate_request(request, AuthenticateRequestOptions())

	if not request_state.is_signed_in:
		raise HTTPException(status_code=401, detail='Unauthorized')

	try:
		auth_state = request_state.to_auth()
	except Exception as e:
		logger.error(f'Error converting request state to auth state: {e}')
		raise HTTPException(status_code=500, detail='Internal Server Error')

	user_id: str | None = None

	if isinstance(auth_state, SessionAuthObjectV2):
		user_id = auth_state.sub
	elif isinstance(auth_state, SessionAuthObjectV1):
		user_id = auth_state.user_id
	elif isinstance(auth_state, OAuthMachineAuthObject):
		user_id = auth_state.user_id
	elif isinstance(auth_state, APIKeyMachineAuthObject):
		user_id = auth_state.user_id

	if user_id is None:
		raise HTTPException(status_code=401, detail='Unauthorized')

	return user_id
