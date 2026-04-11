from rest_framework import serializers
from .models import Product, Category


class CreateProductSerializer(serializers.ModelSerializer):

    class Meta:
        model = Product
        fields = ("title", "description", "price", "status", "category")

class ListProductSerializer(serializers.ModelSerializer):

    class Meta:
        model = Product
        fields = ("id", "title", "description", "price", "status", "category")


class CreateCategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = "__all__"


class BulkProductSerializer(serializers.Serializer):
    products = CreateProductSerializer(many=True)
    