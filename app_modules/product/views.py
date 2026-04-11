from django.shortcuts import render
from rest_framework.viewsets import GenericViewSet
from rest_framework.views import APIView
from rest_framework.mixins import CreateModelMixin, ListModelMixin, UpdateModelMixin, DestroyModelMixin
from rest_framework.permissions import IsAuthenticated
from django.db import connection

from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q

from .serializers import CreateProductSerializer, ListProductSerializer, CreateCategorySerializer, BulkProductSerializer
from .models import Product, Category
from .renderer import CustomAesRenderer

from rest_framework.decorators import action
from .tasks import bulk_insert_products


class ProductView(CreateModelMixin, ListModelMixin, UpdateModelMixin, DestroyModelMixin, GenericViewSet):
    serializer_class = CreateProductSerializer
    permission_classes = [IsAuthenticated]
    # queryset = Product.objects.raw("select * from product_product")
    # queryset = Product.objects.filter()

    def get_serializer_class(self):
        if self.action in ["create", "update", "delete"]:
            return CreateProductSerializer
        else:
            return ListProductSerializer
    
    def get_renderers(self):
        if self.action in ["list", "search"]:
            return CustomAesRenderer
        return super().get_renderers()

    def get_queryset(self):
        queryset = Product.objects.filter(status=Product.ACTIVE)
        return queryset

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        print('instance: ', instance)
        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)


    @action(detail=False, url_path="search", methods=["GET"])
    def search(self, request, **kwargs):
        q = request.GET.get("q")
        # print('q: ', q)

        # products = Product.objects.raw("SELECT title FROM product_product LIKE %s", ["q"])
        # print('products: ', products)
        
        # with connection.cursor() as cursor:
        #     cursor.execute("SELECT title FROM product_product LIKE %?%", (q))
        #     row = cursor.fetchall()
        products = Product.objects.filter(Q(title__icontains=q))
        searialize = CreateProductSerializer(products, many=True)
        return Response(searialize.data)


class CreateCategoryView(CreateModelMixin, GenericViewSet):
    serializer_class = CreateCategorySerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        # data = serializer.data
        # query = f"INSERT INTO product_category VALUES ({data.get("name")});"
        # category = Category.objects.raw(query)
        # print('category: ', category)

        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)


class BulkInsertProductsView(APIView):

    def post(self, request):
        serializer = BulkProductSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        products = serializer.validated_data["products"]
        task = bulk_insert_products.delay(products)

        return Response({"task_id": task.id, "status": "Queue"}, status=status.HTTP_201_CREATED)


