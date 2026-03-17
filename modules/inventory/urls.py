from django.urls import path
from . import views

urlpatterns = [
    path('', views.list_inventory, name='list_inventory'),
    path('create/', views.create_inventory, name='create_inventory'),
    path('<int:inventory_id>/', views.get_inventory, name='get_inventory'),
    path('sku/<str:sku>/', views.get_inventory_by_sku, name='get_inventory_by_sku'),
    path('<int:inventory_id>/update/', views.update_inventory, name='update_inventory'),
    path('<int:inventory_id>/delete/', views.delete_inventory, name='delete_inventory'),
    path('low-stock/', views.low_stock_items, name='low_stock_items'),
]
