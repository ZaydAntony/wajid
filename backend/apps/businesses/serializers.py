from rest_framework import serializers

from .geo import get_coordinates
from .models import Business


class BusinessSerializer(serializers.ModelSerializer):

    class Meta:
        model = Business

        fields = [
            "id",
            "category",
            "trading_name",
            "business_status",
            "registration_no",
            "kra_pin",
            "phone",
            "email",
            "postal_address",
            "postal_code",
            "physical_address",
            "latitude",
            "longitude",
            "country",
            "created_at",
        ]

        read_only_fields = ["id", "created_at", "latitude", "longitude"]

    def create(self, validated_data):
        coords = get_coordinates(validated_data["physical_address"])
        if coords:
            validated_data["latitude"], validated_data["longitude"] = coords
        return super().create(validated_data)

    def update(self, instance, validated_data):
        address = validated_data.get("physical_address")
        if address and address != instance.physical_address:
            coords = get_coordinates(address)
            if coords:
                validated_data["latitude"], validated_data["longitude"] = coords
        return super().update(instance, validated_data)


class MapBusinessSerializer(serializers.ModelSerializer):

    class Meta:
        model = Business
        fields = ["id", "trading_name", "category", "physical_address", "latitude", "longitude"]


class NearbyBusinessSerializer(serializers.ModelSerializer):
    distance_km = serializers.FloatField(read_only=True)

    class Meta:
        model = Business
        fields = [
            "id", "trading_name", "category", "physical_address",
            "latitude", "longitude", "distance_km",
        ]        