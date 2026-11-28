from decimal import Decimal, InvalidOperation

from rest_framework import serializers

from .models import Business

MAP_FIELDS = [
    "id", "trading_name", "category", "street", "area", "city",
    "location_description", "physical_address",
    "latitude", "longitude", "location_accuracy",
]


class CoordinateField(serializers.DecimalField):
    """Accepts the long numbers a browser gives (e.g. -1.2911234567)
    and rounds them to the 6 decimals the database stores."""

    def __init__(self, limit, **kwargs):
        super().__init__(
            max_digits=9, decimal_places=6,
            min_value=-limit, max_value=limit,
            required=False, allow_null=True, **kwargs
        )

    def to_internal_value(self, data):
        try:
            data = Decimal(str(data)).quantize(Decimal("0.000001"))
        except (InvalidOperation, ValueError):
            self.fail("invalid")
        return super().to_internal_value(data)


class BusinessSerializer(serializers.ModelSerializer):
    latitude = CoordinateField(limit=90)
    longitude = CoordinateField(limit=180)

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
            "id", "created_at", "physical_address", "location_accuracy",
        ]
        extra_kwargs = {"trading_name": {"required": True, "allow_blank": False}}

    def validate(self, attrs):
        # Coordinates come from the "Get location" button as a pair.
        # Both are set, or neither.
        business = self.instance   # None when registering
        lat = attrs.get("latitude", getattr(business, "latitude", None))
        lng = attrs.get("longitude", getattr(business, "longitude", None))
        if (lat is None) != (lng is None):
            raise serializers.ValidationError(
                "latitude and longitude must be sent together."
            )

        if "latitude" in attrs or "longitude" in attrs:
            attrs["location_accuracy"] = "pinned" if lat is not None else "none"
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