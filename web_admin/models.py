from django.db import models


class Product(models.Model):
    STATUS_CHOICES = [
        ('new', 'New'),
        ('processed', 'Processed'),
        ('failed', 'Failed'),
        ('corrected', 'Corrected'),
        ('validated', 'Validated'),
    ]

    name = models.CharField(max_length=500)
    brand = models.CharField(max_length=200, null=True, blank=True, db_index=True)
    category = models.CharField(max_length=200, null=True, blank=True)
    source_url = models.URLField(max_length=1000, unique=True)
    image_urls = models.JSONField(default=list)
    seller_name = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    confidence = models.FloatField(null=True, blank=True)

    original_brand = models.CharField(max_length=200, null=True, blank=True)
    original_category = models.CharField(max_length=200, null=True, blank=True)
    was_corrected = models.BooleanField(default=False)
    use_for_training = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'products'
        ordering = ['-id']

    def __str__(self):
        return f"{self.name} ({self.brand})"

    def mark_as_corrected(self):
        self.was_corrected = True
        self.status = 'corrected'
        self.use_for_training = True
        self.save()