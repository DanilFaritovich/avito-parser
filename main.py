from dotenv import load_dotenv
from app.database import get_session
from app.parser.avito_parser import AvitoParser
from app.repositories.query_repository import QueryRepository
from app.repositories.cards_repository import CardsRepository
from app.service.parser_service import ParserService
from app.seed import seed_queries
from app.exporter.csv_exporter import CsvExporter

import logging

# Настройка вывода в консоль
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def parse_data():
    seed_queries()
    parser_service = ParserService(
        parser=AvitoParser(headless=False),
        query_repository=QueryRepository(db),
        card_repository=CardsRepository(db),
    )
    parser_service.parse()

def read_cards():
    cards = CardsRepository(db).get_cards()
    print(len(cards))
    for card in cards:
        print(card)

def save_data():
    exporter = CsvExporter(
        card_repository=CardsRepository(db),
        query_repository=QueryRepository(db),
    )
    exporter.save()

if __name__ == '__main__':
    load_dotenv()
    db = get_session()
    # read_cards()
    # parse_data()
    save_data()
    