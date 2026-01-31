from django.db import transaction
from django.core.exceptions import ValidationError
from .models import Product, StockMovement, Sale, SaleItem

@transaction.atomic
def apply_stock_movement(product: Product, movement_type: str, qty: int, note: str = "") -> StockMovement:
    qty = int(qty)
    if qty <= 0:
        raise ValidationError("La quantité doit être > 0.")

    product = Product.objects.select_for_update().get(pk=product.pk)

    if movement_type == StockMovement.IN_:
        product.stock_qty += qty
    elif movement_type == StockMovement.OUT:
        if product.stock_qty < qty:
            raise ValidationError(f"Stock insuffisant pour {product.name} (reste {product.stock_qty}).")
        product.stock_qty -= qty
    else:
        raise ValidationError("Type de mouvement invalide.")

    product.save()

    return StockMovement.objects.create(
        product=product,
        type=movement_type,
        qty=qty,
        note=note,
    )

@transaction.atomic
def create_sale(customer_name: str, items: list[dict]) -> Sale:
    """
    items = [{"product_id": 1, "qty": 2}, ...]
    """
    sale = Sale.objects.create(customer_name=customer_name or "")

    for it in items:
        product = Product.objects.select_for_update().get(pk=it["product_id"])
        qty = int(it["qty"])

        if qty <= 0:
            raise ValidationError("Quantité invalide dans la vente.")

        if product.stock_qty < qty:
            raise ValidationError(f"Stock insuffisant pour {product.name} (reste {product.stock_qty}).")

        SaleItem.objects.create(
            sale=sale,
            product=product,
            qty=qty,
            unit_price=product.price,
        )

        product.stock_qty -= qty
        product.save()

        StockMovement.objects.create(
            product=product,
            type=StockMovement.OUT,
            qty=qty,
            note=f"Vente #{sale.id}",
        )

    return sale