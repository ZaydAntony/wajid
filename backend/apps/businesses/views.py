import math
from decimal import Decimal

from django.db.models import Q

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsBusiness

from .models import Business
from .renderers import BusinessBrowsableAPIRenderer
from .serializers import (
    BusinessSerializer,
    MapBusinessSerializer,
    NearbyBusinessSerializer,
    SetLocationSerializer,
)


# Create, view, update and delete businesses
class BusinessViewSet(viewsets.ModelViewSet):

    serializer_class = BusinessSerializer
    permission_classes = [IsBusiness]

    # The browsable API shows a "Get location" button on the register form
    renderer_classes = [JSONRenderer, BusinessBrowsableAPIRenderer]

    # Only show businesses belonging to the logged-in user
    def get_queryset(self):
        businesses = Business.objects.filter(owner=self.request.user)
        return businesses.order_by("created_at")

    # Save the logged-in user as the business owner
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    # Check before deleting a business
    def perform_destroy(self, instance):

        # getattr returns None if that app doesn't exist yet, so this never crashes
        for name in ["applications", "certificates"]:
            related = getattr(instance, name, None)

            if related is not None and related.exists():
                raise ValidationError(
                    f"Cannot delete a business that has {name}."
                )

        instance.delete()

    # Update business location
    @action(
        detail=True,
        methods=["post"],
        url_path="set-location",
        serializer_class=SetLocationSerializer,
    )
    def set_location(self, request, pk=None):

        business = self.get_object()

        serializer = SetLocationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        latitude = serializer.validated_data["latitude"]
        longitude = serializer.validated_data["longitude"]

        business.latitude = Decimal(str(round(latitude, 6)))
        business.longitude = Decimal(str(round(longitude, 6)))
        business.location_accuracy = "pinned"

        business.save()

        return Response(BusinessSerializer(business).data)


# Show all businesses that have coordinates
class MapBusinessList(ListAPIView):

    serializer_class = MapBusinessSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    queryset = Business.objects.exclude(
        latitude__isnull=True
    ).exclude(
        longitude__isnull=True
    )


# Get a number from the URL
def read_number(request, name, default=None):

    value = request.query_params.get(name, default)

    try:
        number = float(value)
        return number

    except (TypeError, ValueError):
        raise ValidationError({
            name: "Please enter a valid number."
        })


# Calculate distance between two locations
def distance_km(lat1, lng1, lat2, lng2):

    # Convert coordinates to radians
    lat1 = math.radians(lat1)
    lng1 = math.radians(lng1)
    lat2 = math.radians(lat2)
    lng2 = math.radians(lng2)

    # Calculate the difference between coordinates
    lat_difference = lat2 - lat1
    lng_difference = lng2 - lng1

    # Calculate distance
    a = (
        math.sin(lat_difference / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(lng_difference / 2) ** 2
    )

    distance = 6371 * 2 * math.asin(math.sqrt(a))

    return distance


# Find businesses near the user's location
class NearbyBusinessList(APIView):

    permission_classes = [AllowAny]

    def get(self, request):

        # Get coordinates and search radius
        latitude = read_number(request, "lat")
        longitude = read_number(request, "lng")
        radius = read_number(request, "radius_km", 10)

        # Check latitude
        if latitude < -90 or latitude > 90:
            raise ValidationError({
                "lat": "Latitude must be between -90 and 90."
            })

        # Check longitude
        if longitude < -180 or longitude > 180:
            raise ValidationError({
                "lng": "Longitude must be between -180 and 180."
            })

        # Check radius
        if radius <= 0:
            raise ValidationError({
                "radius_km": "Radius must be greater than 0."
            })

        # Get businesses with saved locations
        businesses = Business.objects.exclude(
            latitude__isnull=True
        ).exclude(
            longitude__isnull=True
        )

        # Filter businesses by category
        category = request.query_params.get("category")

        if category:
            businesses = businesses.filter(category=category)

        # Search businesses by name or location
        search = request.query_params.get("search", "").strip()

        if search:
            businesses = businesses.filter(
                Q(trading_name__icontains=search)
                | Q(street__icontains=search)
                | Q(area__icontains=search)
                | Q(city__icontains=search)
            )

        nearby_businesses = []

        # Calculate distance for each business
        for business in businesses:

            business_latitude = float(business.latitude)
            business_longitude = float(business.longitude)

            distance = distance_km(
                latitude,
                longitude,
                business_latitude,
                business_longitude
            )

            # Only add businesses within the selected radius
            if distance <= radius:

                business.distance_km = round(distance, 2)

                nearby_businesses.append(business)

        # Arrange businesses from nearest to furthest
        nearby_businesses.sort(
            key=lambda business: business.distance_km
        )

        # Return the nearby businesses
        serializer = NearbyBusinessSerializer(
            nearby_businesses,
            many=True
        )

        return Response(serializer.data)
