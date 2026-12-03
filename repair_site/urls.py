"""repair_site URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from repairs.views import home_view
from repairs import views

from django.conf import settings
from django.conf.urls.static import static
from repairs.views import Register, home_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('register/', Register.as_view(), name='register'),
    path('repairs/', include('repairs.urls')),
    path('', include('django.contrib.auth.urls')),
    path('', home_view, name='home'),
    path('reviews/', views.ReviewList.as_view(), name='review-list'),
    path('prices/', views.PriceListView.as_view(), name='price-list'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)