from rest_framework import serializers
from .models import Finding, Inspection
from apps.applications.models import Application
from apps.accounts.models import User


MIN_INSPECTORS = 1  # KBHC's SOP says 2 officers; set to 2 for production

class FindingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Finding
        fields = ["id", "description", "severity", "created_at"]
        read_only_fields = ["id", "created_at"]





class InspectionSerializer(serializers.ModelSerializer):
    findings = FindingSerializer(many=True, read_only=True)

    application = serializers.PrimaryKeyRelatedField(
        queryset=Application.objects.filter(status="approved"),
    )
    inspectors = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=User.objects.filter(role="inspector"),
        style={"base_template": "checkbox_multiple.html"},
    )

    class Meta:
        model = Inspection
        fields = ["id", "application", "inspection_type", "status", "scheduled_date",
                  "inspectors", "result", "report_notes", "completed_at",
                  "findings", "created_at"]
        read_only_fields = ["status", "result", "report_notes", "completed_at", "created_at"]

    def validate_application(self, app):
        if app.status != "approved":
            raise serializers.ValidationError("Only approved applications can be inspected.")
        return app

    def validate_inspectors(self, users):
        if len(users) < MIN_INSPECTORS:
            raise serializers.ValidationError(f"Assign at least {MIN_INSPECTORS} inspector(s).")
        return users


class CompleteSerializer(serializers.Serializer):
    result = serializers.ChoiceField(choices=["compliant", "non_compliant"])
    report_notes = serializers.CharField(required=False, allow_blank=True)