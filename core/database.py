import psycopg2
import json
from typing import List
from core.models import Product, ProductStatus


class DatabaseManager:
    def __init__(self, db_url: str):
        self.db_url = db_url
        self.conn = psycopg2.connect(db_url)
        print("Database connection established")

    def add_product(self, product: Product) -> bool:
        query = """
                INSERT INTO products (name, brand, category, source_url, image_urls, seller_name, status, confidence,
                                      use_for_training, was_corrected, created_at, updated_at)
                VALUES (%(name)s, %(brand)s, %(category)s, %(source_url)s, %(image_urls)s::jsonb, %(seller_name)s,
                        %(status)s, %(confidence)s, %(use_for_training)s, %(was_corrected)s, NOW(), \
                        NOW()) ON CONFLICT (source_url) DO
                UPDATE SET
                    name = EXCLUDED.name,
                    brand = EXCLUDED.brand,
                    category = EXCLUDED.category,
                    image_urls = EXCLUDED.image_urls,
                    status = EXCLUDED.status,
                    confidence = EXCLUDED.confidence,
                    use_for_training = EXCLUDED.use_for_training,
                    was_corrected = EXCLUDED.was_corrected,
                    updated_at = NOW();
                """
        try:
            with self.conn.cursor() as cursor:
                product_dict = product.to_dict()

                if 'id' in product_dict:
                    del product_dict['id']

                product_dict['image_urls'] = json.dumps(product_dict['image_urls'])

                cursor.execute(query, product_dict)
                self.conn.commit()
            print(f"Product saved: {product.name}")
            return True
        except Exception as e:
            print(f"Error saving product: {e}")
            self.conn.rollback()
            return False

    def get_products_by_brand(self, brand: str, limit: int = 20, offset: int = 0) -> List[Product]:
        query = """
                SELECT id,
                       name,
                       brand,
                       category,
                       source_url,
                       image_urls,
                       seller_name,
                       status,
                       confidence
                FROM products
                WHERE brand = %s
                ORDER BY id DESC LIMIT %s
                OFFSET %s
                """
        try:
            with self.conn.cursor() as cursor:
                cursor.execute(query, (brand, limit, offset))
                results = cursor.fetchall()

            products = []
            for row in results:
                product = Product(
                    id=row[0],
                    name=row[1],
                    brand=row[2],
                    category=row[3],
                    source_url=row[4],
                    image_urls=row[5],
                    seller_name=row[6],
                    status=ProductStatus(row[7]),
                    confidence=row[8]
                )
                products.append(product)
            return products
        except Exception as e:
            print(f"Error fetching products: {e}")
            return []

    def get_all_brands(self) -> List[str]:
        query = "SELECT DISTINCT brand FROM products WHERE brand IS NOT NULL ORDER BY brand"
        try:
            with self.conn.cursor() as cursor:
                cursor.execute(query)
                return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            print(f"Error fetching brands: {e}")
            return []

    def close(self):
        if self.conn:
            self.conn.close()
            print("Database connection closed")