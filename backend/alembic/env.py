from sqlalchemy import create_engine, pool

from alembic import context
from app.core.config import Settings
from app.models import User

url = Settings().database_url.get_secret_value()
metadata = User.metadata

if context.is_offline_mode():
    context.configure(url=url, target_metadata=metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    engine = create_engine(url, poolclass=pool.NullPool)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=metadata)
        with context.begin_transaction():
            context.run_migrations()
