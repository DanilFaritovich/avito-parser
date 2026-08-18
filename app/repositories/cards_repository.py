from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.cards import Card


class CardsRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_cards(self) -> list[Card]:
        return self.db.query(Card).all()

    def get_filtered_cards(
        self,
        query
    ) -> list[Card]:
        """Get up to 5 cheapest valid cards for an article."""

        self.set_ranks(query)

        stmt = (
            select(Card)
            .where(
                Card.price.is_not(None),
                Card.search_query == query
            )
            .order_by(Card.price.asc())
            .limit(5)
        )

        return list(self.db.scalars(stmt).all())

    def set_ranks(self, query: str) -> None:
        cards = (
            self.db.query(Card)
            .filter(
                Card.search_query == query,
                Card.price.is_not(None),
            )
            .order_by(Card.price.asc())
            .all()
        )

        for rank, card in enumerate(cards, start=1):
            card.price_rank = rank

        self.db.commit()

    def get_card_by_query(self, query: str) -> Card | None:
        return self.db.query(Card).filter(Card.search_query == query).first()
    
    def create(self, listing_data: dict) -> Card | None:
        """Создать запись в БД, если такой card ещё не существует."""

        existing_card = self.db.scalar(
            select(Card).where(Card.url == listing_data["url"])
        )

        if existing_card is not None:
            return None

        card = Card(**listing_data)

        self.db.add(card)

        return card
        
    def exists_by_url(self, url: str) -> bool:
        """Проверить существование по URL"""
        return self.db.query(Card).filter(
            Card.url == url
        ).first() is not None
    
    def commit(self):
        self.db.commit()