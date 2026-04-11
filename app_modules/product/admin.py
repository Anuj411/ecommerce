from django.contrib import admin
from app_modules.product.models import Product, Category


admin.site.register(Product)
admin.site.register(Category)
