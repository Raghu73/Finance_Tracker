"""
URL configuration for finance_tacker project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
"""



from django.contrib import admin
from django.urls import path,include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('finance.urls')),
    path('accounts/', include('django.contrib.auth.urls')),
]
