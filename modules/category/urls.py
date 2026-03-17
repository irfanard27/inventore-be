from django.urls import path
from . import views

urlpatterns = [
    # Category URLs
    path('', views.list_categories, name='list_categories'),
    path('create/', views.create_category, name='create_category'),
    path('<int:category_id>/', views.get_category, name='get_category'),
    path('<int:category_id>/update/', views.update_category, name='update_category'),
    path('<int:category_id>/delete/', views.delete_category, name='delete_category'),
]