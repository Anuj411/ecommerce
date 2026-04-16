from celery import shared_task
from .models import Product, Category, ProductFile
from django.db import transaction

import csv
from io import StringIO
from django.core.files.base import ContentFile


@shared_task()
def bulk_insert_products(product_list):
    
    try:
        products_objs = [
            Product(
                title=item["title"],
                description=item["description"],
                price=item["price"],
                category_id=item["category"]
            )
            for item in product_list
        ]

        with transaction.atomic():
            Product.objects.bulk_create(products_objs, batch_size=500, ignore_conflicts=True)
    
        return {"success": "true"}

    except Exception as e:
        pass



@shared_task()
def export_products():

    try:
        products = Product.objects.select_related("category")
        print('products: ', products)

        row = [item.name for item in products.model._meta.get_fields()]
        print('row: ', row)

        csv_buffer = StringIO()
        csv_writer = csv.writer(csv_buffer)
        csv_writer.writerow(row)

        for item in products:
            csv_writer.writerow([item.title, item.description, item.price, item.status, item.category.name])

        csv_file = ContentFile(csv_buffer.getvalue().encode('utf-8'))

        product_file = ProductFile()
        product_file.file.save('output.csv', csv_file)
    
    except Exception as e:
        print(e)
    
    return {"success": True}

