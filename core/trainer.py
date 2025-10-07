import shutil
from pathlib import Path
from typing import List, Dict
from ultralytics import YOLO
import requests
from PIL import Image
from io import BytesIO


class ModelTrainer:
    def __init__(self, base_model_path: str = 'best_a.pt', dataset_dir: str = 'training_dataset'):
        self.base_model_path = base_model_path
        self.dataset_dir = Path(dataset_dir)
        self.images_dir = self.dataset_dir / 'images'
        self.labels_dir = self.dataset_dir / 'labels'

    def prepare_training_data(self, products: List[Dict]) -> bool:
        print(f"Preparing training data for {len(products)} products...")

        for split in ['train', 'val']:
            (self.images_dir / split).mkdir(parents=True, exist_ok=True)
            (self.labels_dir / split).mkdir(parents=True, exist_ok=True)

        classes = {}
        class_counter = 0

        for idx, product in enumerate(products):
            brand = product['brand']
            category = product['category']
            class_name = f"{brand}_{category}"

            if class_name not in classes:
                classes[class_name] = class_counter
                class_counter += 1

            split = 'train' if idx % 5 != 0 else 'val'

            for img_idx, img_url in enumerate(product['image_urls'][:3]):  # Максимум 3 зображення
                try:
                    image_name = f"{product['id']}_{img_idx}.jpg"
                    image_path = self.images_dir / split / image_name

                    response = requests.get(img_url, timeout=10)
                    img = Image.open(BytesIO(response.content))
                    img = img.convert('RGB')
                    img.save(image_path)

                    label_path = self.labels_dir / split / f"{product['id']}_{img_idx}.txt"
                    with open(label_path, 'w') as f:
                        f.write(f"{classes[class_name]} 0.5 0.5 1.0 1.0\n")

                except Exception as e:
                    print(f"Error processing {img_url}: {e}")
                    continue

        self._create_data_yaml(classes)

        print(f"Training data prepared: {len(classes)} classes")
        return True

    def _create_data_yaml(self, classes: Dict[str, int]):
        data_yaml = {
            'path': str(self.dataset_dir.absolute()),
            'train': 'images/train',
            'val': 'images/val',
            'nc': len(classes),
            'names': {v: k for k, v in classes.items()}
        }

        yaml_path = self.dataset_dir / 'data.yaml'
        with open(yaml_path, 'w') as f:
            import yaml
            yaml.dump(data_yaml, f)

        print(f"Created {yaml_path}")

    def train_model(self, epochs: int = 50, batch_size: int = 16):
        print(f"Starting training for {epochs} epochs...")

        model = YOLO(self.base_model_path)

        results = model.train(
            data=str(self.dataset_dir / 'data.yaml'),
            epochs=epochs,
            batch=batch_size,
            imgsz=640,
            patience=10,
            save=True,
            project='training_runs',
            name='retrained_model',
            exist_ok=True
        )

        print("Training completed!")
        return results

    def export_trained_model(self, output_path: str = 'best_retrained.pt'):
        latest_run = Path('training_runs/retrained_model/weights/best.pt')
        if latest_run.exists():
            shutil.copy(latest_run, output_path)
            print(f"Model exported to {output_path}")
            return True
        return False