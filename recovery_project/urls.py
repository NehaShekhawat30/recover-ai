"""
URL configuration for recovery_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from rest_framework.routers import DefaultRouter
from recovery_agent.views import dashboard, trigger_generate_data, trigger_run_batch, trigger_evaluate_promises
from recovery_agent.api_views import RecoveryCaseViewSet, FailedSubscriptionEventViewSet

router = DefaultRouter()
router.register(r'cases', RecoveryCaseViewSet, basename='case')
router.register(r'events', FailedSubscriptionEventViewSet, basename='event')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', dashboard, name='dashboard'),
    path('api/trigger/generate/', trigger_generate_data, name='trigger_generate'),
    path('api/trigger/run/', trigger_run_batch, name='trigger_run'),
    path('api/trigger/evaluate_promises/', trigger_evaluate_promises, name='trigger_evaluate_promises'),
    path('api/v1/', include(router.urls)),
]
