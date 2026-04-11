from django.db import models
from app_modules.core.models import BaseModel


class Category(models.Model):
    name = models.CharField(max_length=255)


class Product(BaseModel):
    ACTIVE = "active"
    INACTIVE = "inactive"

    CHOICES = (
        (ACTIVE, "Active"),
        (INACTIVE, "Inactive"),
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(decimal_places=2, max_digits=10)
    status = models.CharField(max_length=100, choices=CHOICES, default=ACTIVE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="product_set", null=True, blank=True)

    # def __str__(self):
    #     return self.title




    