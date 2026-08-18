import csv
from pathlib import Path

from app.repositories.cards_repository import CardsRepository
from app.repositories.query_repository import QueryRepository


class CsvExporter:
    FIELDNAMES = [
        "article_number",
        "search_query",
        "title",
        "price",
        "location",
        "condition",
        "url",
        "price_rank",
        "checked_at",
    ]

    def __init__(
        self,
        card_repository: CardsRepository,
        query_repository: QueryRepository,
        output_path: str = "result.csv",
    ) -> None:
        self.card_repository = card_repository
        self.query_repository = query_repository
        self.output_path = Path(output_path)

    def get_results(self, query: str) -> list[dict]:
        """Получить объявления из БД и подготовить данные для CSV."""

        cards = self.card_repository.get_filtered_cards(query)

        return [
            {
                "article_number": card.article_number,
                "search_query": card.search_query,
                "title": card.title,
                "price": card.price,
                "location": card.location,
                "condition": card.condition,
                "url": card.url,
                "price_rank": card.price_rank,
                "checked_at": card.checked_at,
            }
            for card in cards
        ]

    def save(self) -> None:
        """Сохранить результаты из БД в CSV."""

        results = []
        queries = self.query_repository.get_queries()
        for query in queries:
            cards = self.get_results(query.value)
            if not cards:
                cards.append(
                    {
                        "article_number": 0,
                        "search_query": query.value,
                        "title": "не найдено",
                        "price": 0.0,
                        "location": "не найдено",
                        "condition": "не найдено",
                        "url": "не найдено",
                        "price_rank": 0.0,
                        "checked_at": "не найдено",
                    }
                )
            for card in cards:
                card["price"] = str(card["price"]).replace(".", ",") if card["price"] is not None else ""
                card["price_rank"] = str(card["price_rank"]).replace(".", ",") if card["price_rank"] is not None else ""
            results.extend(cards)

        self.output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with self.output_path.open(
            "w",
            encoding="utf-8-sig",
            newline="",
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=self.FIELDNAMES,
                delimiter=";",
            )

            writer.writeheader()
            writer.writerows(results)