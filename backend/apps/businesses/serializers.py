
from rest_framework import serializers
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
            "country",
            "created_at",
        ]

        read_only_fields = ["id", "created_at"]

        
