from blog.exceptions import (
    AuthException,
    HttpException,
    InvalidArgumentException,
    PostNotFoundException,
)
from blog.http.actions.action import Action
from blog.http.auth.authentication import TokenAuthentication
from blog.http.request import Request
from blog.http.response import ErrorResponse, Response, SuccessfulResponse
from blog.repositories.posts.interface import PostsRepository
from blog.uuid import UUID


class DeletePost(Action):
    def __init__(
        self, posts_repository: PostsRepository, authentication: TokenAuthentication
    ) -> None:
        self._posts = posts_repository
        self._authentication = authentication

    def handle(self, request: Request) -> Response:
        try:
            user = self._authentication.user(request)
        except AuthException as error:
            return ErrorResponse(str(error), status=401)
        try:
            uuid = UUID(request.query("uuid"))
        except (HttpException, InvalidArgumentException) as error:
            return ErrorResponse(str(error), status=400)
        try:
            post = self._posts.get(uuid)
            if post.user_uuid != user.uuid:
                return ErrorResponse("Only the author can delete this post", status=403)
            self._posts.delete(uuid)
        except PostNotFoundException as error:
            return ErrorResponse(str(error), status=404)
        return SuccessfulResponse()
