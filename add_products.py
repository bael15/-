# add_products.py

import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tg_shop.settings")
django.setup()

from shop.models import Product
from django.core.files import File

# Путь к изображению
image_path = 'media/products/newlogo.png'

# Проверка: не добавлен ли уже
if not Product.objects.filter(title="Шоро Аралаш 1 литр").exists():
    with open(image_path, 'rb') as img_file:
        product = Product(
            title="Шоро Аралаш 1 литр",
            description="Освежающий напиток. 1 литр.",
            price=100.00,
            stock=100,
        )
        product.image.save("newlogo.png", File(img_file), save=True)

    print("Товар добавлен.")
else:
    print("Товар уже существует.")
