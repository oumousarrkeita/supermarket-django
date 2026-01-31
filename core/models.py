from django.db import models
from django.utils import timezone

# Create your models here.


class Category(models.Model):
    name = models.CharField(max_length=120, unique=True)

    def __str__(self):
        return self.name

class Supplier(models.Model):
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=50, blank=True)
    address = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return self.name

class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products", null=True, blank=True)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name="products", null=True, blank=True)

    name = models.CharField(max_length=200)
    sku = models.CharField(max_length=80, unique=True)  # code produit
    price = models.PositiveIntegerField()               # FCFA
    stock_qty = models.IntegerField(default=0)
    low_stock_threshold = models.IntegerField(default=5)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.name} ({self.sku})"

class StockMovement(models.Model):
    IN_ = "IN"
    OUT = "OUT"
    TYPE_CHOICES = [(IN_, "Entrée"), (OUT, "Sortie")]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="movements")
    type = models.CharField(max_length=3, choices=TYPE_CHOICES)
    qty = models.IntegerField()
    note = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.type} {self.qty} - {self.product.sku}"

class Sale(models.Model):
    created_at = models.DateTimeField(default=timezone.now)
    customer_name = models.CharField(max_length=150, blank=True)

    def __str__(self):
        return f"Sale #{self.id} - {self.created_at.date()}"

    @property
    def total(self):
        return sum(item.total for item in self.items.all())

class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    qty = models.PositiveIntegerField()
    unit_price = models.PositiveIntegerField()

    @property
    def total(self):
        return self.qty * self.unit_price