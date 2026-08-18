from pathlib import Path

from app.database import Base, engine, get_session
from app.models.query import Query


QUERIES_FILE = Path("data/queries.txt")


def load_queries(path: Path) -> list[str]:
    return [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def seed_queries() -> None:
    Base.metadata.create_all(bind=engine)

    queries = load_queries(QUERIES_FILE)

    if not queries:
        return

    session = get_session()

    try:
        existing_queries = {
            query.value
            for query in session.query(Query).all()
        }

        for value in queries:
            if value not in existing_queries:
                session.add(Query(value=value))

        session.commit()

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


if __name__ == "__main__":
    seed_queries()