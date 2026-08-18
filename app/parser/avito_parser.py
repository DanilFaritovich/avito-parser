import logging
import os
from dataclasses import dataclass

from camoufox.sync_api import Camoufox
from dotenv import load_dotenv
from playwright.sync_api import Page

from app.models.query import Query

load_dotenv()

logger = logging.getLogger(__name__)


class AvitoParser:
    def __init__(
        self,
        headless: bool = True,
        humanize: bool = True,
    ) -> None:
        self.main_url = os.getenv(
            "AVITO_URL",
            "https://www.avito.ru/",
        )
        self.headless = headless
        self.humanize = humanize

    def parse(self, query: Query) -> list[dict]:
        """
        Parse Avito search results.

        Browser lifecycle is completely managed inside this method.
        """
        logger.info("Starting Avito parsing for query=%r", query)

        with Camoufox(
            headless=self.headless,
            humanize=self.humanize,
        ) as browser:
            page = browser.new_page()

            self._open_main_page(page)

            self.set_search_filters(page, query)

            page.wait_for_timeout(6000)

            items = self._parse_items(page, query.value)

        logger.info("Parsed %d items from Avito", len(items))

        return items

    def _open_main_page(
        self,
        page: Page,
    ) -> None:
        """Open Avito main page."""

        logger.debug("Opening main page: %s", self.main_url)

        page.goto(
            self.main_url,
            wait_until="domcontentloaded",
        )

    def set_region(self, page: Page):
        try:
            page.get_by_text("Во всех регионах", exact=True).click()
        except Exception:
            return
        
        clear_button = page.locator(
            '[data-marker="popup-location/region/clearButton"]'
        )
        clear_button.click()

        locator = page.get_by_text(os.getenv("SEARCH_REGION", ""), exact=True)

        locator.click()

        save_button = page.locator(
            '[data-marker="popup-location/save-button"]'
        )

        save_button.click()

    def find_query(self, page: Page, query: Query):
        search_input = page.locator(
            '[data-marker="search-form/suggest/input"]'
        )

        search_input.click()
        search_input.fill(query.value)
        page.locator(
            '[data-marker="search-form/submit-button"]'
        ).click()

    def set_page_filter(self, page: Page):
        page.wait_for_timeout(2000)
        try:
            page.locator(
                'label:has(input[type="radio"])'
            ).filter(
                has_text="Новые"
            ).click()
        except Exception:
            logger.info("Could not find 'Новые' radio button")
        page.wait_for_timeout(2000)
        page.locator('a[data-marker="sort/title"]').click()
        page.wait_for_timeout(2000)
        page.locator(
            '[data-marker="sort/custom-option(1)"]'
        ).click()
        page.wait_for_timeout(2000)
        page.locator(
            '[data-marker="filters/localPriority/localPriority"]'
        ).click()

    def set_search_filters(self, page: Page, query: Query):
        """Set search filters."""
        self.set_region(page)
        self.find_query(page, query)
        self.set_page_filter(page)

    def _parse_items(
        self,
        page: Page,
        search_query: str,
    ) -> list[dict]:
        """Parse items from current Avito page and format for DB insertion."""
        items: list[dict] = []

        logger.debug("Parsing items from the current page")

        # Select all item containers
        cards = page.locator('[data-marker="item"]')
        
        count = cards.count()
        logger.debug("Found %d items on the page", count)

        for i in range(count):
            card = cards.nth(i)
            
            try:
                # 1. Extract Title
                title_element = card.locator('[data-marker="item-title"]')
                if not title_element.is_visible():
                    continue
                title = title_element.inner_text().strip()

                # 2. Extract Price
                price_element = card.locator('[data-marker="item-price-value"]')
                price_str = price_element.inner_text().strip()
                
                # Clean price string
                clean_price_str = price_str.replace("\u00a0", "").replace(" ", "").replace("₽", "").strip()
                
                price = None
                if clean_price_str and clean_price_str.isdigit():
                    price = float(clean_price_str)
                elif clean_price_str:
                    logger.warning(f"Could not parse price from: '{price_str}' for item: {title}")
                    # Depending on requirements, you might want to skip items without valid prices
                    # continue 

                # 3. Extract URL
                url_element = card.locator('a[itemprop="url"]').first
                relative_url = url_element.get_attribute("href")
                
                if not relative_url:
                    relative_url = title_element.get_attribute("href")

                if not relative_url:
                    continue

                # Construct absolute URL
                if relative_url.startswith("/"):
                    full_url = f"{self.main_url.rstrip('/')}{relative_url}"
                else:
                    full_url = relative_url
                
                # 4. Extract Location (City)
                location_element = card.locator('[data-marker="item-location"] span').first
                location = location_element.inner_text().strip() if location_element.is_visible() else None

                # 5. Extract Condition (New/Used)
                condition = None
                badges = card.locator('[data-marker^="iva-item/"]')
                badge_count = badges.count()
                
                for j in range(badge_count):
                    badge = badges.nth(j)
                    badge_text = badge.inner_text().strip()
                    if "Новое" in badge_text:
                        condition = "new"
                        break
                    elif "Б/у" in badge_text or "Подержанное" in badge_text:
                        condition = "used"
                        break

                # 6. Extract Article Number from item-sp-params
                # Example content: "Оригинал • 55121R0000" or "223112R020"
                sp_params_element = card.locator('[data-marker="item-sp-params"]').first
                
                article_number = None
                if sp_params_element.is_visible():
                    sp_text = sp_params_element.inner_text().strip()
                    
                    # Try to extract article number. 
                    # Heuristic: split by '•' and take the last part, then strip.
                    parts = [p.strip() for p in sp_text.split('•')]
                    
                    potential_article = ""
                    if len(parts) > 1:
                        potential_article = parts[-1]
                    elif parts:
                        potential_article = parts[0]
                        
                    # Clean up potential article: remove spaces, check if it looks like an article
                    cleaned_potential = potential_article.replace(" ", "")
                    
                    # Simple validation: should be alphanumeric and not empty
                    if cleaned_potential and cleaned_potential.isalnum():
                        article_number = cleaned_potential

                # If article_number is still None, raise an error or skip
                if not article_number:
                    logger.error(f"Article number not found for item: {title} ({full_url}). Sp-params: '{sp_params_element.inner_text().strip() if sp_params_element.is_visible() else 'N/A'}'")
                    # Option 1: Skip this item
                    continue
                    # Option 2: Raise exception to stop parsing
                    # raise ValueError(f"Article number not found for item: {title}")

                # Prepare data dictionary matching the Card model
                listing_data = {
                    "article_number": article_number,
                    "search_query": search_query,
                    "title": title,
                    "price": price,
                    "location": location,
                    "condition": condition,
                    "url": full_url,
                }
                
                items.append(listing_data)

            except Exception as e:
                logger.error("Error parsing item %d: %s", i, e)
                continue

        return items