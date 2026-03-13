from django.urls import path
from . import views

urlpatterns = [
    path('', views.classroom_list, name='classroom_list'),
    path('create/', views.classroom_create, name='classroom_create'),
    path('<int:pk>/', views.classroom_detail, name='classroom_detail'),
    path('join/', views.join_classroom, name='join_classroom'),
    path('<int:pk>/export/', views.export_results, name='export_results'),
]
