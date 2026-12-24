"""Create two local demo accounts and sample interactions in one transaction."""

import os

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import passwords
from app.models import Comment, Follow, Like, Post, User


def main():
    settings = Settings()
    password = os.environ.get("DEMO_PASSWORD", "")
    if settings.app_env != "development" or not 8 <= len(password) <= 128:
        raise SystemExit("Requires development and DEMO_PASSWORD (8-128 characters)")
    engine = create_engine(
        settings.database_url.get_secret_value(), hide_parameters=True
    )
    with Session(engine) as db, db.begin():
        names = ["demo_alice", "demo_bob"]
        if db.scalar(select(User.id).where(User.username.in_(names))):
            print("Demo username already in use; no changes.")
            return
        alice, bob = [
            User(
                username=name,
                email=f"{name}@example.com",
                display_name=name,
                password_hash=passwords.hash(password),
            )
            for name in names
        ]
        db.add_all([alice, bob])
        db.flush()
        post = Post(author_id=alice.id, content="Hello, forum!")
        db.add(post)
        db.flush()
        db.add_all(
            [
                Comment(post_id=post.id, author_id=bob.id, content="Welcome!"),
                Like(post_id=post.id, user_id=bob.id),
                Follow(follower_id=bob.id, following_id=alice.id),
            ]
        )


if __name__ == "__main__":
    main()
