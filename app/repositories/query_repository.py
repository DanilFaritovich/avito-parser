from sqlalchemy.orm import Session
from app.models.query import Query


class QueryRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_queries(self) -> list[Query]:
        return self.db.query(Query).all()

    def get_first_not_parsed(self) -> Query | None:
        return self.db.query(Query).filter(Query.is_parsed == False).first()

    def update_query(self, query: Query):
        self.db.commit()