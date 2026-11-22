from django.db.models import F, FloatField, Q, Value
from django.db.models.functions import ACos, Cast, Cos, Least, Radians, Sin
from rest_framework import viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny

from apps.accounts.permissions import IsBusiness
from .models import Business
from .serializers import  BusinessSerializer,MapBusinessSerializer,NearbyBusinessSerializer



class BusinessViewSet(viewsets.ModelViewSet):
    serializer_class = BusinessSerializer
    permission_classes = [IsBusiness]

    def get_queryset(self):
        return Business.objects.filter(owner=self.request.user).order_by("created_at")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class MapBusinessList(ListAPIView):
    serializer_class = MapBusinessSerializer
    permission_classes = [AllowAny]
    pagination_class = None
    queryset = Business.objects.exclude(latitude__isnull=True)


def get_number(params, name, default=None):
    try:
        return float(params.get(name, default))
    except (TypeError, ValueError):
        raise ValidationError({name: "A valid number is required."})


class NearbyBusinessList(ListAPIView):
    serializer_class = NearbyBusinessSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        params = self.request.query_params

        lat = get_number(params, "lat")
        lng = get_number(params, "lng")
        radius = get_number(params, "radius_km", 10)

        if not -90 <= lat <= 90:
            raise ValidationError({"lat": "Latitude must be between -90 and 90."})
        if not -180 <= lng <= 180:
            raise ValidationError({"lng": "Longitude must be between -180 and 180."})
        if not 0 < radius <= 20000:
            raise ValidationError({"radius_km": "Radius must be greater than 0 and at most 20000."})

        # Cast the Decimal columns to float so they can be mixed with the user's float values
        business_lat = Cast(F("latitude"), FloatField())
        business_lng = Cast(F("longitude"), FloatField())

        # Spherical law of cosines: angle between the user and each business
        cos_angle = (
            Sin(Radians(Value(lat))) * Sin(Radians(business_lat))
            + Cos(Radians(Value(lat))) * Cos(Radians(business_lat))
            * Cos(Radians(business_lng) - Radians(Value(lng)))
        )

        businesses = (
            Business.objects
            .exclude(latitude__isnull=True)
            .exclude(longitude__isnull=True)
            .annotate(distance_km=ACos(Least(cos_angle, Value(1.0))) * 6371)
            .filter(distance_km__lte=radius)
            .order_by("distance_km")
        )

        category = params.get("category")
        if category:
            businesses = businesses.filter(category=category)

        search = params.get("search", "").strip()
        if search:
            businesses = businesses.filter(
                Q(trading_name__icontains=search) | Q(physical_address__icontains=search)
            )

        return businesses