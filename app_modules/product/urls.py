
from django.contrib import admin
from django.urls import path, include

from .views import ProductView, CreateCategoryView, BulkInsertProductsView, ExportProductsView
from rest_framework import routers

router = routers.DefaultRouter()
router.register(r"products", ProductView, basename="products")
router.register(r"category", CreateCategoryView, basename="category")


urlpatterns = [
    path("", include(router.urls)),
    path("products/bulk", BulkInsertProductsView.as_view(), name="bulk-product"),
    path("products/export", ExportProductsView.as_view(), name="export-product"),


]


