
from celery import shared_task
from .models import Product, Category

@shared_task(bind=True)
def bulk_insert_products(self, product_data: list):

    try:
        products = [
            Product(
                title=item["title"], description=item["description"], price=item["price"], category_id=item["category"]
            )
            for item in product_data
        ]
        
        Product.objects.bulk_create(
            products,
            ignore_conflicts=True,
            batch_size=500
        )

        return {
            "status": "success"
        }
    except Exception as e:
        print(e)
        raise Exception("Failed")