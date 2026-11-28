from rest_framework import serializers

from .geo import get_coordinates
from .models import Business

ADDRESS_FIELDS = ["street", "area", "city", "county"]

MAP_FIELDS = [
    "id", "trading_name", "category", "street", "area", "city",
    "location_description", "physical_address",
    "latitude", "longitude", "location_accuracy",
]


class BusinessSerializer(serializers.ModelSerializer):
    class Meta:
        model = Business
        fields = [
            "id", "category", "trading_name", "business_status",
            "registration_no", "kra_pin", "phone", "email",
            "postal_address", "postal_code",
            "street", "building", "area", "city", "county", "country",
            "location_description", "physical_address",
            "latitude", "longitude", "location_accuracy", "created_at",
        ]
        read_only_fields = [
            "id", "created_at", "physical_address",
            "latitude", "longitude", "location_accuracy",
        ]
        extra_kwargs = {"trading_name": {"required": True, "allow_blank": False}}

    def validate(self, attrs):
        business = self.instance   # None when creating

        # An exact pin set by the owner is never replaced by the geocoder
        if business and business.location_accuracy == "pinned":
            return attrs

        # When updating, only look up the location again if the address changed
        if business:
            changed = any(
                field in attrs and attrs[field] != getattr(business, field)
                for field in ADDRESS_FIELDS
            )
            if not changed:
                return attrs

        def get(field):
            return attrs.get(field, getattr(business, field, ""))

        result = get_coordinates(get("street"), get("area"), get("city"))
        if result:
            attrs["latitude"], attrs["longitude"], attrs["location_accuracy"] = result
        else:
            attrs["latitude"] = None
            attrs["longitude"] = None
            attrs["location_accuracy"] = "none"
        return attrs


class SetLocationSerializer(serializers.Serializer):
    latitude = serializers.FloatField(min_value=-90, max_value=90)
    longitude = serializers.FloatField(min_value=-180, max_value=180)


class MapBusinessSerializer(serializers.ModelSerializer):
    class Meta:
        model = Business
        fields = MAP_FIELDS


class NearbyBusinessSerializer(serializers.ModelSerializer):
    distance_km = serializers.FloatField(read_only=True)

    class Meta:
        model = Business
        fields = MAP_FIELDS + ["distance_km"]