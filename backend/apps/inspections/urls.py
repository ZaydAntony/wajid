from django.urls import path
from rest_framework.routers import SimpleRouter
from .views import CompleteViewSet, FindingViewSet, InspectionViewSet

router = SimpleRouter()
router.register("inspections", InspectionViewSet, basename="inspection")

urlpatterns = router.urls + [
    path("inspections/<int:inspection_pk>/findings/",
         FindingViewSet.as_view({"get": "list", "post": "create"})),
    path("inspections/<int:inspection_pk>/findings/<int:pk>/",
         FindingViewSet.as_view({"get": "retrieve", "delete": "destroy"})),
    path("inspections/<int:inspection_pk>/complete/",
         CompleteViewSet.as_view({"post": "create"})),
]