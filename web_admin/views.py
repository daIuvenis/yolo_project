from django.http import JsonResponse
from .models import Product


def product_stats(request):
    total_products = Product.objects.count()
    brands_count = Product.objects.values('brand').distinct().count()

    return JsonResponse({
        'total_products': total_products,
        'brands_count': brands_count,
        'sellers_count': Product.objects.values('seller_name').distinct().count()
    })


def get_brands(request):
    brands = Product.objects.values_list('brand', flat=True).distinct().order_by('brand')
    brands = [brand for brand in brands if brand]

    return JsonResponse({
        'brands': list(brands),
        'count': len(brands)
    })


def get_products_by_brand(request, brand):
    limit = int(request.GET.get('limit', 20))
    offset = int(request.GET.get('offset', 0))

    products = Product.objects.filter(brand=brand).order_by('-id')[offset:offset + limit]

    products_data = []
    for product in products:
        products_data.append({
            'id': product.id,
            'name': product.name,
            'brand': product.brand,
            'category': product.category,
            'source_url': product.source_url,
            'image_urls': product.image_urls,
            'seller_name': product.seller_name,
            'status': product.status,
            'confidence': product.confidence,
            'created_at': product.created_at.isoformat() if product.created_at else None,
            'updated_at': product.updated_at.isoformat() if product.updated_at else None,
        })

    total_count = Product.objects.filter(brand=brand).count()

    return JsonResponse({
        'brand': brand,
        'products': products_data,
        'count': len(products_data),
        'total': total_count,
        'limit': limit,
        'offset': offset
    })


def training_stats(request):
    total = Product.objects.count()
    corrected = Product.objects.filter(was_corrected=True).count()
    for_training = Product.objects.filter(use_for_training=True).count()
    validated = Product.objects.filter(status='validated').count()

    return JsonResponse({
        'total_products': total,
        'corrected_products': corrected,
        'ready_for_training': for_training,
        'validated_products': validated,
        'correction_rate': round(corrected / total * 100, 2) if total > 0 else 0
    })