from django.urls import path
from . import views
from . import views_api

urlpatterns = [
    # Country CRUD
    path('countries/', views.country_list, name='country_list'),
    path('countries/create/', views.country_create, name='country_create'),
    path('countries/update/<int:pk>/', views.country_update, name='country_update'),
    path('countries/delete/<int:pk>/', views.country_delete, name='country_delete'),

    # Category CRUD
    path('categories/', views.category_list, name='category_list'),
    path('categories/create/', views.category_create, name='category_create'),
    path('categories/update/<int:pk>/', views.category_update, name='category_update'),
    path('categories/delete/<int:pk>/', views.category_delete, name='category_delete'),
    
    path("calculator/", views.calculator_view, name="calculator"),

    # API
    path('api/countries', views_api.search_countries),
    path('api/categories', views_api.search_categories),
    path('api/destination', views_api.search_destination),
    path('api/calculate', views_api.calculate_freight),
]
