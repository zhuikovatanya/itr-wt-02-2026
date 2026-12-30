from blog.exceptions import AuthException, AuthTokenRepositoryException
from blog.http.actions.action import Action
from blog.http.auth.authentication import TokenAuthentication
from blog.http.request import Request
from blog.http.response import ErrorResponse, Response, SuccessfulResponse
from blog.repositories.auth_tokens.interface import AuthTokensRepository


class Logout(Action):
    def __init__(
        self,
        authentication: TokenAuthentication,
        auth_tokens_repository: AuthTokensRepository,
    ) -> None:
        self._authentication = authentication
        self._tokens = auth_tokens_repository

    def handle(self, request: Request) -> Response:
        try:
            token, _ = self._authentication.authenticate(request)
            self._tokens.delete(token.token)
        except AuthException as error:
            return ErrorResponse(str(error), status=401)
        except AuthTokenRepositoryException:
            # Два почти одновременных выхода могут увидеть один и тот же токен.
            return ErrorResponse("Token is no longer active", status=401)
        return SuccessfulResponse()
