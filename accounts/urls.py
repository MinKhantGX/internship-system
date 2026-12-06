from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('lecturer/', views.lecturer_dashboard, name='lecturer_dashboard'),
    
    path('profile/', views.profile, name='profile'),
    
    path('register/', views.register, name='register'),
    
    path('request/new/', views.create_request, name='create_request'),
    path('request/<int:pk>/<str:status>/', views.update_request_status, name='update_request_status'),
]