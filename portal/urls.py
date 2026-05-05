from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('search/', views.search_view, name='search'),
    path('profile/<str:profile_id>/', views.profile_detail_view, name='profile_detail'),
    path('account/', views.account_view, name='account'),
    path('logout/', views.logout_view, name='logout'),
]