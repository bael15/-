from django.db import models


class TelegramUser(models.Model):
    telegram_id = models.BigIntegerField(unique=True)
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255, default="") 
    phone = models.CharField(max_length=20, default="Не указан")
    address = models.CharField(max_length=255, default="Адрес не указан")

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def __str__(self):
        return f"{self.full_name} ({self.phone})"


class Product(models.Model):
    title = models.CharField(max_length=255, default="Без названия")
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(default="Описание отсутствует")
    stock = models.PositiveIntegerField()
    image = models.ImageField(upload_to="products/", default="default.jpg")  # убедись, что default.jpg существует

    def __str__(self):
        return self.title

    @property
    def image_url(self):
        if self.image and hasattr(self.image, 'url'):
            return self.image.url
        return ''


class CartItem(models.Model):
    user = models.ForeignKey(TelegramUser, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def total_price(self):
        return self.quantity * self.product.price

    def __str__(self):
        return f"{self.product.title} x {self.quantity}"


class Order(models.Model):
    STATUS_CHOICES = [
        ("ожидает оплаты", "Ожидает оплаты"),
        ("ожидает подтверждения", "Ожидает подтверждения"),
        ("подтвержден", "Подтвержден"),
    ]

    user = models.ForeignKey(TelegramUser, on_delete=models.CASCADE)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default="ожидает оплаты")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Заказ #{self.id} — {self.user.full_name}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()

    def total_price(self):
        return self.product.price * self.quantity

    def __str__(self):
        return f"{self.product.title} x {self.quantity}"
