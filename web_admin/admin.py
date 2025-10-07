from django.contrib import admin
from django.utils.html import format_html
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'brand', 'category', 'seller_name', 'status_badge', 'confidence', 'correction_badge',
                    'created_at']
    list_filter = ['brand', 'category', 'seller_name', 'status', 'was_corrected', 'use_for_training']
    search_fields = ['name', 'brand', 'category']
    readonly_fields = ['created_at', 'updated_at', 'original_brand', 'original_category']
    actions = ['mark_for_training', 'validate_products', 'export_training_data']

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'brand', 'category', 'seller_name')
        }),
        ('URLs', {
            'fields': ('source_url', 'image_urls')
        }),
        ('Status & Confidence', {
            'fields': ('status', 'confidence')
        }),
        ('Training Data', {
            'fields': ('original_brand', 'original_category', 'was_corrected', 'use_for_training'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def status_badge(self, obj):
        colors = {
            'new': 'gray',
            'processed': 'green',
            'failed': 'red',
            'corrected': 'orange',
            'validated': 'blue',
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            color, obj.get_status_display()
        )

    status_badge.short_description = 'Status'

    def correction_badge(self, obj):
        if obj.was_corrected:
            return format_html(
                '<span style="color: orange;">✏️ Corrected</span>'
            )
        return format_html('<span style="color: green;">✅ Original</span>')

    correction_badge.short_description = 'Correction'

    def mark_for_training(self, request, queryset):
        updated = queryset.update(use_for_training=True)
        self.message_user(request, f'{updated} products marked for training.')

    mark_for_training.short_description = 'Mark selected for training'

    def validate_products(self, request, queryset):
        """Підтвердити правильність продуктів"""
        updated = queryset.update(status='validated', use_for_training=True)
        self.message_user(request, f'{updated} products validated.')

    validate_products.short_description = 'Validate selected products'

    def export_training_data(self, request, queryset):
        from django.http import HttpResponse
        import json

        training_data = []
        for product in queryset.filter(use_for_training=True):
            training_data.append({
                'image_urls': product.image_urls,
                'brand': product.brand,
                'category': product.category,
                'label': f"{product.brand}_{product.category}"
            })

        response = HttpResponse(json.dumps(training_data, indent=2), content_type='application/json')
        response['Content-Disposition'] = 'attachment; filename="training_data.json"'
        return response

    export_training_data.short_description = 'Export training data (JSON)'

    def save_model(self, request, obj, form, change):
        if change:
            original = Product.objects.get(pk=obj.pk)

            if original.brand != obj.brand or original.category != obj.category:
                if not obj.original_brand:
                    obj.original_brand = original.brand
                if not obj.original_category:
                    obj.original_category = original.category

                obj.mark_as_corrected()

        super().save_model(request, obj, form, change)