from django.urls import path
from . import views
from .views_api import RegisterAPI, LoginAPI

urlpatterns = [
    # monolith
    path('register/', views.register_view, name = 'register'),
    path('login/', views.login_view, name = 'login'),
    path('logout/', views.logout_view, name = 'logout'),
    path('', views.home_view, name = 'home'),

    # API + DRF
    path('api/register/', RegisterAPI.as_view(), name='api_register'),
    path('api/login/', LoginAPI.as_view(), name='api_login'),
]