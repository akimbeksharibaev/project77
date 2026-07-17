from django.urls import path
from . import views

app_name = 'certificates'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('list/', views.certificate_list, name='list'),
    path('new/', views.certificate_create, name='create'),
    path('<int:pk>/', views.certificate_detail, name='detail'),
    path('<int:pk>/edit/', views.certificate_edit, name='edit'),
    path('<int:pk>/delete/', views.certificate_delete, name='delete'),
]
