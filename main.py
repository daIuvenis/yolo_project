import os
import threading
import sys
from selenium import webdriver
import requests
import django

from core.processor import Processor
from core.scraper import YupooScraper
from telegram_bot.bot import YupooTelegramBot


class YupooApplication:
    def __init__(self, db_url: str = None, telegram_token: str = None):
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_admin.settings')
        django.setup()

        self.processor = Processor(model_path='best_a.pt')
        self.driver = self._setup_driver()
        self.scraper = YupooScraper(self.driver)
        self.telegram_bot = None

        if telegram_token:
            from web_admin.models import Product as DjangoProduct
            self.telegram_bot = YupooTelegramBot(telegram_token, DjangoProduct)

    def _setup_driver(self):
        options = webdriver.EdgeOptions()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        return webdriver.Edge(options=options)

    def run_scraping(self, sellers: list, confidence_threshold: float = 0.77):
        from web_admin.models import Product as DjangoProduct
        req_session = requests.Session()

        for seller in sellers:
            print(f"\n--- Start scraping seller: {seller} ---")

            for product_data in self.scraper.scrape_seller(seller, max_albums=10):
                best_tags = None

                for image_url in product_data["image_urls"][:2]:
                    print(f"  > Analyzing image: {image_url[:50]}...")

                    tags = self.processor.get_tags_from_image(image_url, session=req_session)

                    if tags and tags['confidence'] >= confidence_threshold:
                        print(f"  > Found: {tags['brand']}_{tags['category']} (conf: {tags['confidence']:.2f})")
                        best_tags = tags
                        break
                    else:
                        if tags:
                            print(f"  > Skipped (confidence {tags['confidence']:.2f})")
                        else:
                            print(f"  > No objects detected")

                if best_tags and best_tags.get('brand') and best_tags.get('category') and best_tags.get(
                        'confidence') is not None:
                    DjangoProduct.objects.update_or_create(
                        source_url=product_data['source_url'],
                        defaults={
                            'name': f"{best_tags['brand']} {best_tags['category']}",
                            'brand': best_tags['brand'],
                            'category': best_tags['category'],
                            'image_urls': product_data['image_urls'],
                            'seller_name': product_data['seller_name'],
                            'status': 'processed',
                            'confidence': best_tags['confidence']
                        }
                    )
                    print(f"Product saved: {best_tags['brand']} {best_tags['category']}")
                else:
                    print(f"No valid objects found in album: {product_data['source_url']}")

    def start_telegram_bot(self):
        if self.telegram_bot:
            bot_thread = threading.Thread(target=self.telegram_bot.run)
            bot_thread.daemon = True
            bot_thread.start()
            print("Telegram bot started in background thread")

    def start_django_admin(self):
        def run_django():
            from django.core.management import execute_from_command_line
            execute_from_command_line(['manage.py', 'runserver', '8000', '--noreload'])

        django_thread = threading.Thread(target=run_django)
        django_thread.daemon = True
        django_thread.start()
        print("Django admin started on http://localhost:8000/admin")

    def shutdown(self):
        if self.driver:
            self.driver.quit()
        print("Application shutdown complete")


def setup_django():
    import django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_admin.settings')
    django.setup()

    from django.core.management import execute_from_command_line
    execute_from_command_line(['manage.py', 'makemigrations'])
    execute_from_command_line(['manage.py', 'migrate'])


def main():
    TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "YOUR_BOT_TOKEN_HERE")
    SELLERS = ["vetementsshop", "noghost"]

    print("Starting Yupoo Application...")

    app = YupooApplication(telegram_token=TELEGRAM_TOKEN)

    try:
        if TELEGRAM_TOKEN != "YOUR_BOT_TOKEN_HERE":
            app.start_telegram_bot()
        else:
            print("Telegram token not set. Bot disabled.")

        app.start_django_admin()

        print("\nStarting scraping process...")
        app.run_scraping(SELLERS)

        print("\nAll services are running!")
        print("Django Admin: http://localhost:8000/admin")
        print("Telegram Bot: Check your bot")
        print("\nPress Ctrl+C to stop all services...")

        import time
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nShutting down...")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        app.shutdown()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "setup":
        setup_django()
    else:
        main()