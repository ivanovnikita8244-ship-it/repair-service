from django.urls import path
from . import views
from django.views.generic.base import TemplateView

urlpatterns = [
    path('', views.request_create, name='repair-create'),
    path('list/', views.RequestList.as_view(), name='repair-list'),
    path('<int:pk>/', views.RequestDetail.as_view(), name='repair-detail'),
    path('instructions/', TemplateView.as_view(template_name='repairs/instructions.html'), name='instructions'),
    path('profile/', views.ProfileUpdateView.as_view(), name='profile'),
]