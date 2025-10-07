from ultralytics import YOLO
from PIL import Image
import requests
from typing import Optional, Dict
from core.models import Product, ProductStatus


class Processor:
    def __init__(self, model_path: str = 'best_a.pt'):
        print("Loading AI model...")
        self.model = YOLO(model_path)
        print("Model was successfully loaded")

    def get_tags_from_image(self, image_url: str, session: requests.Session) -> Optional[Dict]:
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Referer': 'https://x.yupoo.com/'
            }
            response = session.get(image_url, headers=headers, stream=True, timeout=15)
            response.raise_for_status()

            if 'image' not in response.headers.get('Content-Type', ''):
                return None

            image = Image.open(response.raw)
            results = self.model(image)

            for result in results:
                if len(result.boxes) > 0:
                    box = result.boxes[0]
                    class_name = self.model.names[int(box.cls[0])]
                    confidence = float(box.conf[0])
                    parts = class_name.split('_')
                    if len(parts) >= 2:
                        brand = parts[0]
                        category = "_".join(parts[1:])
                        return {
                            "brand": brand,
                            "category": category,
                            "confidence": confidence
                        }
            return None
        except Exception as e:
            print(f"Error processing image {image_url}: {e}")
            return None

    def create_product_from_tags(self, tags: Dict, product_data: Dict) -> Product:
        return Product(
            id=None,
            name=f"{tags['brand']} {tags['category']}",
            brand=tags['brand'],
            category=tags['category'],
            source_url=product_data['source_url'],
            image_urls=product_data['image_urls'],
            seller_name=product_data['seller_name'],
            status=ProductStatus.PROCESSED,
            confidence=tags['confidence']
        )