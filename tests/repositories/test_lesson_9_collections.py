from datetime import UTC, datetime, timedelta

import pytest

from blog.auth_token import AuthToken
from blog.exceptions import AuthTokenRepositoryException, PostNotFoundException
from blog.post import Post
from blog.uuid import UUID
from tests.fakes import InMemoryAuthTokensRepository, InMemoryPostsRepository


def test_in_memory_tokens_delete_only_the_selected_token():
    repo = InMemoryAuthTokensRepository()
    expires = datetime.now(UTC) + timedelta(days=1)
    first, second = (AuthToken(label, UUID.random(), expires) for label in ("one", "two"))
    repo.save(first)
    repo.save(second)
    repo.delete("one")
    assert repo.get("two") == second
    with pytest.raises(AuthTokenRepositoryException):
        repo.get("one")
    with pytest.raises(AuthTokenRepositoryException):
        repo.delete("one")


def test_in_memory_posts_get_and_delete():
    repo = InMemoryPostsRepository()
    post = Post(UUID.random(), UUID.random(), "A", "B")
    repo.save(post)
    assert repo.get(post.uuid) == post
    repo.delete(post.uuid)
    with pytest.raises(PostNotFoundException):
        repo.get(post.uuid)
    with pytest.raises(PostNotFoundException):
        repo.delete(post.uuid)
