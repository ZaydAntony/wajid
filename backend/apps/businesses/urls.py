from django.urls import path, include
from rest_framework.routers import SimpleRouter

from .views import BusinessViewSet

router = SimpleRouter()
router.register("businesses", BusinessViewSet, basename="business")

urlpatterns = [
    path("", include(router.urls)),
]