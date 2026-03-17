from django.urls import path
from . import views

urlpatterns = [
    path('', views.list_warehouses, name='list_warehouses'),
    path('create/', views.create_warehouse, name='create_warehouse'),
    path('<int:warehouse_id>/', views.get_warehouse, name='get_warehouse'),
    path('<int:warehouse_id>/update/', views.update_warehouse, name='update_warehouse'),
    path('<int:warehouse_id>/delete/', views.delete_warehouse, name='delete_warehouse'),
]
