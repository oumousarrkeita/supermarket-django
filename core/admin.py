from django.contrib import admin, messages
from django.core.exceptions import ValidationError

from .models import Category, Supplier, Product, StockMovement, Sale, SaleItem
from .services import apply_stock_movement


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    search_fields = ("name", "phone")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "sku", "price", "stock_qty", "is_active")
    list_filter = ("is_active", "category")
    search_fields = ("name", "sku")


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ("product", "type", "qty", "created_at")
    list_filter = ("type", "created_at")
    search_fields = ("product__name", "product__sku")

    def save_model(self, request, obj, form, change):
        if change:
            messages.error(request, "Modification bloquée: supprime et recrée le mouvement pour éviter des erreurs de stock.")
            return

        try:
            apply_stock_movement(
                product=obj.product,
                movement_type=obj.type,
                qty=obj.qty,
                note=obj.note,
            )
            messages.success(request, "Mouvement enregistré et stock mis à jour ")
        except ValidationError as e:
            messages.error(request, f"Erreur: {e}")


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 1


@admin.action(description="Appliquer la vente (déduire le stock)")
def apply_sale(modeladmin, request, queryset):
    from django.db import transaction
    from .models import StockMovement, Product

    applied = 0

    for sale in queryset:
        with transaction.atomic():
            # Block applying twice
            if StockMovement.objects.filter(note=f"Vente #{sale.id}").exists():
                continue

            # Lock products for safety
            items = sale.items.select_related("product").all()
            for item in items:
                product = Product.objects.select_for_update().get(pk=item.product_id)

                if product.stock_qty < item.qty:
                    raise ValidationError(f"Stock insuffisant pour {product.name} (reste {product.stock_qty}).")

                product.stock_qty -= item.qty
                product.save()

                StockMovement.objects.create(
                    product=product,
                    type=StockMovement.OUT,
                    qty=item.qty,
                    note=f"Vente #{sale.id}",
                )

            applied += 1

    messages.success(request, f"{applied} vente(s) appliquée(s). Stock mis à jour ")


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ("id", "created_at", "customer_name", "total")
    inlines = [SaleItemInline]
    actions = [apply_sale]