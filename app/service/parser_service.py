from datetime import datetime, timezone

from app.parser.avito_parser import AvitoParser
from app.repositories.query_repository import QueryRepository
from app.repositories.cards_repository import CardsRepository

from app.models.cards import Card

class ParserService:
    def __init__(self, parser: AvitoParser, query_repository: QueryRepository, card_repository: CardsRepository):
        self.parser = parser
        self.query_repository = query_repository
        self.card_repository = card_repository

    def parse(self):
        while True:
            query = self.query_repository.get_first_not_parsed()
            if query is None:
                return
            items = self.parser.parse(query)
            for item in items:
                self.card_repository.create(item)
            query.is_parsed = True
            query.parsed_at = datetime.now(timezone.utc)
            self.query_repository.update_query(query)