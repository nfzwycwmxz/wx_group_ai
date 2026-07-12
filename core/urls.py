"""
URL patterns for core app.
"""
from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('webhook/message/', views.webhook_message, name='webhook_message'),
    path('health/', views.health_check, name='health_check'),
]
