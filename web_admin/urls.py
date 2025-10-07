from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/stats/', views.product_stats, name='product_stats'),
    path('api/brands/', views.get_brands, name='get_brands'),
    path('api/brands/<str:brand>/products/', views.get_products_by_brand, name='get_products_by_brand'),
    path('api/training-stats/', views.training_stats, name='training_stats'),
]