from sqlalchemy import text

from apps.api.db.database import Base, engine
from apps.api.db.models import Document, DocumentChunk


def main():
    with engine.begin() as connection:
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        Base.metadata.create_all(
            connection, tables=[Document.__table__, DocumentChunk.__table__]
        )


if __name__ == "__main__":
    main()
