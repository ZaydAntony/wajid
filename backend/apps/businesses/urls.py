from django.urls import path, include
from rest_framework.routers import SimpleRouter

from .views import BusinessViewSet, MapBusinessList, NearbyBusinessList

router = SimpleRouter()
router.register("businesses", BusinessViewSet, basename="business")

urlpatterns = [
    path("map/businesses/", MapBusinessList.as_view(), name="map-businesses"),
    path("map/nearby/", NearbyBusinessList.as_view(), name="map-nearby"),
    path("", include(router.urls)),
]