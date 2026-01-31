from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.core.exceptions import ValidationError

from .models import Product, StockMovement
from .services import apply_stock_movement
from .models import Category, Supplier, Sale, SaleItem
from .services import create_sale
from django.utils import timezone

# Create your views here.



def dashboard(request):
    products_count = Product.objects.count()
    low_stock = [p for p in Product.objects.all() if p.stock_qty <= p.low_stock_threshold]

    context = {
        "products_count": products_count,
        "low_stock": low_stock[:20],
    }
    return render(request, "core/dashboard.html", context)

def product_list(request):
    q = (request.GET.get("q") or "").strip()

    qs = Product.objects.all().order_by("name")
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(sku__icontains=q))

    return render(request, "core/product_list.html", {"products": qs, "q": q})

def product_detail(request, pk: int):
    product = get_object_or_404(Product, pk=pk)
    movements = product.movements.order_by("-created_at")[:50]
    return render(request, "core/product_detail.html", {"product": product, "movements": movements})

def create_movement(request, pk: int):
    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":
        movement_type = request.POST.get("type", "").strip()
        qty = request.POST.get("qty", "").strip()
        note = request.POST.get("note", "").strip()

        try:
            apply_stock_movement(product, movement_type, int(qty), note=note)
            messages.success(request, "Stock mis à jour ")
            return redirect("core:product_detail", pk=product.pk)
        except (ValueError, ValidationError) as e:
            messages.error(request, f"Erreur: {e}")

    return render(request, "core/create_movement.html", {"product": product, "types": StockMovement.TYPE_CHOICES})

def category_list(request):
    categories = Category.objects.all().order_by("name")
    return render(request, "core/category_list.html", {"categories": categories})

def supplier_list(request):
    suppliers = Supplier.objects.all().order_by("name")
    return render(request, "core/supplier_list.html", {"suppliers": suppliers})

def movement_list(request):
    movements = StockMovement.objects.select_related("product").order_by("-created_at")[:200]
    return render(request, "core/movement_list.html", {"movements": movements})

def sale_list(request):
    sales = Sale.objects.all().order_by("-created_at")[:200]
    return render(request, "core/sale_list.html", {"sales": sales})

def sale_create(request):
    if request.method == "POST":
        customer_name = (request.POST.get("customer_name") or "").strip()
        sku = (request.POST.get("sku") or "").strip()
        qty = (request.POST.get("qty") or "").strip()

        try:
            qty_int = int(qty)
            product = Product.objects.get(sku=sku)

            sale = create_sale(customer_name, items=[{"product_id": product.id, "qty": qty_int}])

            messages.success(request, f"Vente #{sale.id} enregistrée! Total: {sale.total} FCFA")
            return redirect("core:sale_list")
        except Product.DoesNotExist:
            messages.error(request, "SKU introuvable.")
        except (ValueError, ValidationError) as e:
            messages.error(request, f"Erreur: {e}")

    return render(request, "core/sale_create.html")