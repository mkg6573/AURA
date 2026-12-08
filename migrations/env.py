from alembic import context
from sqlalchemy import create_engine, pool, text
from sqlalchemy.exc import OperationalError

from backend.database.connection import database_url
from backend.database.create_tables import Base


if context.is_offline_mode():
    raise RuntimeError("AURA migrations inspect the target schema. Run Alembic with a live PostgreSQL connection.")

engine = create_engine(
    database_url(for_migrations=True), poolclass=pool.NullPool, hide_parameters=True,
    connect_args={"connect_timeout": 10},
)
try:
    with engine.begin() as connection:
        # Render can start more than one instance while a revision is rolling out.
        connection.execute(text("SELECT pg_advisory_xact_lock(468602774858410336)"))
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()
except OperationalError:
    raise RuntimeError("Could not connect to PostgreSQL for the migration. Check DATABASE_URL and DATABASE_DIRECT_URL.") from None
finally:
    engine.dispose()
