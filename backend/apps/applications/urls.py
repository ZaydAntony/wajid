from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import ApplicationViewSet, DecideViewSet, DocumentViewSet, SubmitViewSet

router = DefaultRouter()
router.register("applications", ApplicationViewSet, basename="application")

urlpatterns = router.urls + [
    path("applications/<int:application_pk>/documents/",
         DocumentViewSet.as_view({"get": "list", "post": "create"})),
    path("applications/<int:application_pk>/documents/<int:pk>/",
         DocumentViewSet.as_view({"get": "retrieve", "delete": "destroy"})),
    path("applications/<int:application_pk>/submit/",
         SubmitViewSet.as_view({"post": "create"})),
    path("applications/<int:application_pk>/decide/",
         DecideViewSet.as_view({"post": "create"})),
]