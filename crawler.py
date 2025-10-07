from selenium import webdriver
from core.database import DatabaseManager
from core.processor import Processor
from core.scraper import YupooScraper
from core.models import Product, ProductStatus
import requests



def main():

    DB_URL = "postgresql://postgres:yupoo12@localhost:5432/yupoo_catalog"
    SELLERS = ["vetementsshop", "noghost", "fakelab", "baymaxcloth", "mujichaopaia"]
    CONFIDENCE_THRESHOLD = 0.80

    db = DatabaseManager(DB_URL)
    processor = Processor(model_path='best_a.pt')

    options = webdriver.EdgeOptions()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    driver = webdriver.Edge(options=options)
    scraper = YupooScraper(driver)

    try:
        req_session = requests.Session()

        for seller in SELLERS:
            print(f"\n--- Start scraping seller: {seller} ---")

            for product_data in scraper.scrape_seller(seller, max_albums=20):
                best_tags = None

                for image_url in product_data["image_urls"][:3]:
                    print(f"  > Analyzing image: {image_url[:50]}...")

                    tags = processor.get_tags_from_image(image_url, session=req_session)

                    if tags and tags['confidence'] >= CONFIDENCE_THRESHOLD:
                        print(f"  > Found an object with big confidence: {tags['brand']}_{tags['category']}")
                        best_tags = tags
                        break
                    else:
                        if tags:
                            print(f"  > Object skipped (confidence {tags['confidence']:.2f} to low confidence)")
                        else:
                            print(f"  > no object found")

                if best_tags:
                    product = Product(
                        id=None,
                        name=f"{best_tags['brand']} {best_tags['category']}",
                        brand=best_tags['brand'],
                        category=best_tags['category'],
                        source_url=product_data['source_url'],
                        image_urls=product_data['image_urls'],
                        seller_name=product_data['seller_name'],
                        status=ProductStatus.PROCESSED,
                        confidence=best_tags['confidence']
                    )
                    db.add_product(product)
                else:
                    print(f"Unable to find relevant object in album: {product_data['source_url']}")

    except Exception as e:
        print(f"Global error {e}")
    finally:
        driver.quit()
        db.close()


if __name__ == "__main__":
    main()