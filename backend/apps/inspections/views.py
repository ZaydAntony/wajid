from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.permissions import IsAdmin, IsInspector
from .models import Finding, Inspection
from .serializers import (CompleteSerializer, FindingSerializer, InspectionSerializer)


def visible_inspections(user):
    # Admin sees all. Inspectors see their assigned ones. Business owners see their own.
    if user.role == "admin":
        return Inspection.objects.all()
    if user.role == "inspector":
        return Inspection.objects.filter(inspectors=user)
    return Inspection.objects.filter(application__business__owner=user)


def check_open(inspection):
    if inspection.status != "scheduled":
        raise PermissionDenied("This inspection is no longer open.")


class InspectionViewSet(viewsets.ModelViewSet):
    serializer_class = InspectionSerializer
    http_method_names = ["get", "post", "patch"]

    def get_queryset(self):
        return visible_inspections(self.request.user)

    def get_permissions(self):
        if self.action in ["create", "partial_update"]:
            return [IsAdmin()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        app = serializer.validated_data["application"]
        if app.inspections.filter(status="scheduled").exists():
            raise ValidationError("This application already has a scheduled inspection.")
        serializer.save()

    def perform_update(self, serializer):
        inspection = serializer.instance
        check_open(inspection)
        # only date and inspectors can change
        serializer.save(application=inspection.application)


class FindingViewSet(viewsets.ModelViewSet):
    serializer_class = FindingSerializer
    http_method_names = ["get", "post", "delete"]

    def get_inspection(self):
        return get_object_or_404(visible_inspections(self.request.user),
                                 pk=self.kwargs["inspection_pk"])

    def get_queryset(self):
        return Finding.objects.filter(inspection=self.get_inspection())

    def get_permissions(self):
        if self.action in ["create", "destroy"]:
            return [IsInspector()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        inspection = self.get_inspection()
        check_open(inspection)
        serializer.save(inspection=inspection)

    def perform_destroy(self, instance):
        check_open(instance.inspection)
        instance.delete()


class CompleteViewSet(viewsets.GenericViewSet):
    queryset = Inspection.objects.none()   # placeholder, never used
    serializer_class = CompleteSerializer
    permission_classes = [IsInspector]

    def create(self, request, inspection_pk):
        inspection = get_object_or_404(visible_inspections(request.user), pk=inspection_pk)
        check_open(inspection)

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = serializer.validated_data["result"]

        if result == "compliant" and inspection.findings.filter(severity="major").exists():
            raise ValidationError("Cannot mark compliant: there are major findings.")

        inspection.status = "completed"
        inspection.result = result
        inspection.report_notes = serializer.validated_data.get("report_notes", "")
        inspection.completed_at = timezone.now()
        inspection.save()
        return Response(InspectionSerializer(inspection).data)