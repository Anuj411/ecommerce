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
from .models import Product, Category, ProductFile
from .renderer import CustomAesRenderer, CustomPagination

from rest_framework.decorators import action
from .tasks import bulk_insert_products, export_products

from django.core.cache import cache
from django.contrib.postgres.search import SearchVector
from django.contrib.postgres.search import SearchQuery



class ProductView(CreateModelMixin, ListModelMixin, UpdateModelMixin, DestroyModelMixin, GenericViewSet):
    serializer_class = CreateProductSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination
    # queryset = Product.objects.raw("select * from product_product")
    # queryset = Product.objects.filter()

    def get_serializer_class(self):
        if self.action not in ["create", "update", "delete"]:
            return ListProductSerializer

        return super().get_serializer_class()
    
    def get_renderers(self):
        # if self.action in ["list", "search"]:
        #     return [CustomAesRenderer()]
        return super().get_renderers()

    def get_queryset(self):
        queryset = Product.objects.select_related("category").filter(status=Product.ACTIVE)
        cache.set("products", queryset, 60*15)
        return queryset

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        cache.delete("products")
        
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        cache.delete("products")

        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        print('instance: ', instance)
        self.perform_destroy(instance)
        cache.delete("products")
        return Response(status=status.HTTP_204_NO_CONTENT)


    @action(detail=False, url_path="search", methods=["GET"])
    def search(self, request, **kwargs):
        q = request.GET.get("q")

        vector = SearchVector("title")
        query = SearchQuery(q)

        products = Product.objects.annotate(search=vector).filter(search=query)

        # print('q: ', q)

        # products = Product.objects.raw("SELECT title FROM product_product LIKE %s", ["q"])
        # print('products: ', products)
        
        # with connection.cursor() as cursor:
        #     cursor.execute("SELECT title FROM product_product LIKE %?%", (q))
        #     row = cursor.fetchall()
        # products = Product.objects.filter(Q(title__icontains=q) | Q(description__icontains=q))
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
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CreateProductSerializer(data=request.data, many=True)
        serializer.is_valid(raise_exception=True)

        try:
            products = serializer.data
            task = bulk_insert_products.delay(products)

            response = {
                "task_id": task.id,
                "status": "Queue"
            }

            return Response(response, status=status.HTTP_201_CREATED)
        except Exception as e:
            raise Exception("Error in bulk insert product")



class ExportProductsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        
        export_products.delay()
        return Response({"success": True}, status=status.HTTP_201_CREATED)
    


