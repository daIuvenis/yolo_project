from dataclasses import dataclass
from typing import List, Optional
from enum import Enum


class ProductStatus(Enum):
    NEW = "new"
    PROCESSED = "processed"
    FAILED = "failed"


@dataclass
class Product:
    id: Optional[int]
    name: str
    brand: str
    category: str
    source_url: str
    image_urls: List[str]
    seller_name: str
    status: ProductStatus
    confidence: float
    use_for_training: bool = False
    was_corrected: bool = False

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "brand": self.brand,
            "category": self.category,
            "source_url": self.source_url,
            "image_urls": self.image_urls,
            "seller_name": self.seller_name,
            "status": self.status.value,
            "confidence": self.confidence,
            "use_for_training": self.use_for_training,
            "was_corrected": self.was_corrected
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get('id'),
            name=data['name'],
            brand=data['brand'],
            category=data['category'],
            source_url=data['source_url'],
            image_urls=data['image_urls'],
            seller_name=data['seller_name'],
            status=ProductStatus(data.get('status', 'new')),
            confidence=data.get('confidence', 0.0)
        )
