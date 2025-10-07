import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_admin.settings')
django.setup()

from web_admin.models import Product
from core.trainer import ModelTrainer


def main():
    print("=" * 60)
    print("YOLO Model Retraining System")
    print("=" * 60)

    training_products = Product.objects.filter(
        use_for_training=True,
        brand__isnull=False,
        category__isnull=False
    )

    print(f"\nFound {training_products.count()} products for training")

    if training_products.count() < 10:
        print("Not enough training data (minimum 10 products required)")
        return

    trainer = ModelTrainer(base_model_path='best_a.pt')

    products_data = []
    for product in training_products:
        products_data.append({
            'id': product.id,
            'brand': product.brand,
            'category': product.category,
            'image_urls': product.image_urls
        })

    print("\nPreparing training data...")
    if not trainer.prepare_training_data(products_data):
        print("Failed to prepare training data")
        return

    response = input("\nStart training? (y/n): ")
    if response.lower() != 'y':
        print("Training cancelled")
        return

    print("\nStarting model training...")
    trainer.train_model(epochs=50, batch_size=16)

    print("\nExporting trained model...")
    if trainer.export_trained_model('best_retrained.pt'):
        print("Model successfully retrained and exported!")
        print("\nTo use the new model:")
        print("   1. Backup current model: mv best.pt best_old.pt")
        print("   2. Use new model: mv best_retrained.pt best_a.pt")
        print("   3. Restart crawler and processor")
    else:
        print(" Failed to export model")


if __name__ == "__main__":
    main()