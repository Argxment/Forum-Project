import pytest
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Comment, Follow, Like, Post, User


def test_constraints_and_cascades(client):
    with Session(client.app.state.engine) as db:
        alice, bob = [
            User(
                username=name,
                display_name=name,
                email=f"{name}@example.com",
                password_hash="disabled",
            )
            for name in ["alice", "bob"]
        ]
        db.add_all([alice, bob])
        db.flush()
        post = Post(author_id=alice.id, content="Post")
        db.add(post)
        db.flush()
        db.add_all(
            [
                Follow(follower_id=bob.id, following_id=alice.id),
                Like(user_id=bob.id, post_id=post.id),
                Comment(author_id=bob.id, post_id=post.id, content="Comment"),
            ]
        )
        db.flush()
        for invalid in [
            Follow(follower_id=bob.id, following_id=bob.id),
            Follow(follower_id=bob.id, following_id=alice.id),
            Like(user_id=bob.id, post_id=post.id),
            Post(author_id=-1, content="Bad"),
        ]:
            with pytest.raises(IntegrityError), db.begin_nested():
                db.add(invalid)
                db.flush()
        db.execute(delete(User).where(User.id == alice.id))
        for model in (Post, Comment, Like, Follow):
            assert db.scalar(select(model.id)) is None
