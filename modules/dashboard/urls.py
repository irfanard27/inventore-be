from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_overview, name='dashboard_overview'),
    path('item-count-by-category/', views.item_count_by_category, name='item_count_by_category'),
    path('low-stock-by-warehouse/', views.low_stock_by_warehouse, name='low_stock_by_warehouse'),
    path('quantity-distribution/', views.quantity_distribution_by_category, name='quantity_distribution'),
]
