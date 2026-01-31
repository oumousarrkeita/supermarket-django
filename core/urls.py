from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),

    path("products/", views.product_list, name="product_list"),
    path("products/<int:pk>/", views.product_detail, name="product_detail"),
    path("products/<int:pk>/move/", views.create_movement, name="create_movement"),

    path("categories/", views.category_list, name="category_list"),
    path("suppliers/", views.supplier_list, name="supplier_list"),
    path("movements/", views.movement_list, name="movement_list"),

    path("sales/", views.sale_list, name="sale_list"),
    path("sales/new/", views.sale_create, name="sale_create"),
]