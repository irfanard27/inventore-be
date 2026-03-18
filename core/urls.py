from django.urls import path, include

urlpatterns = [
    path('api/auth/', include('modules.auth.urls')),
    path('api/categories/', include('modules.category.urls')),
    path('api/inventory/', include('modules.inventory.urls')),
    path('api/warehouse/', include('modules.warehouse.urls')),
    path('api/transactions/', include('modules.transaction.urls')),
    path('api/dashboard/', include('modules.dashboard.urls')),
]
