from django.db import models
from app_modules.core.models import BaseModel

from django.contrib.postgres.indexes import GinIndex
import django.contrib.postgres.search as pg_search


class Category(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return str(self.id) +" - "+ self.name


class Product(BaseModel):
    class Meta():
        indexes = [
            models.Index(fields=['category']),
            # GinIndex(fields=['title'])
        ]
    
    ACTIVE = "active"
    INACTIVE = "inactive"

    CHOICES = (
        (ACTIVE, "Active"),
        (INACTIVE, "Inactive"),
    )

    title = models.CharField(max_length=255)
    # title = pg_search.SearchVectorField(null=True)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(decimal_places=2, max_digits=10)
    status = models.CharField(max_length=100, choices=CHOICES, default=ACTIVE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="product_set", null=True, blank=True)

    def __str__(self):
        return str(self.id) +" - "+ self.title

    
class ProductFile(BaseModel):

    file = models.FileField(upload_to='products')




    