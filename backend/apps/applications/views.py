from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from apps.accounts.permissions import IsAdmin, IsBusiness
from .models import Application, Document
from .serializers import (ApplicationSerializer, DecisionSerializer,
                          DocumentSerializer, EmptySerializer)
from .validators import validate_form_data


def visible_applications(user):
    # Admins see everything except drafts. Owners see only their own.
    if user.role == "admin":
        return Application.objects.exclude(status="draft")
    return Application.objects.filter(business__owner=user)


def check_editable(app):
    if app.status not in ["draft", "changes_requested"]:
        raise PermissionDenied("This application can't be edited right now.")


class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicationSerializer
    http_method_names = ["get", "post", "patch"]

    def get_queryset(self):
        return visible_applications(self.request.user)

    def get_permissions(self):
        if self.action in ["create", "partial_update"]:
            return [IsBusiness()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        if serializer.validated_data["business"].owner != self.request.user:
            raise PermissionDenied("Not your business.")
        serializer.save()

    def perform_update(self, serializer):
        app = serializer.instance
        check_editable(app)
        serializer.save(business=app.business, category=app.category)


class DocumentViewSet(viewsets.ModelViewSet):
    serializer_class = DocumentSerializer
    http_method_names = ["get", "post", "delete"]

    def get_application(self):
        return get_object_or_404(
            visible_applications(self.request.user),
            pk=self.kwargs["application_pk"],
        )

    def get_queryset(self):
        return Document.objects.filter(application=self.get_application())

    def get_permissions(self):
        if self.action in ["create", "destroy"]:
            return [IsBusiness()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        app = self.get_application()
        check_editable(app)
        serializer.save(application=app)

    def perform_destroy(self, instance):
        check_editable(instance.application)
        instance.delete()


class SubmitViewSet(viewsets.GenericViewSet):
    queryset=Application.objects.none()
    serializer_class = EmptySerializer
    permission_classes = [IsBusiness]

    def create(self, request, application_pk):
        app = get_object_or_404(visible_applications(request.user), pk=application_pk)
        check_editable(app)
        errors = validate_form_data(app.category, app.form_data)
        if errors:
            raise ValidationError({"form_data": errors})
        if not app.documents.exists():
            raise ValidationError("Upload at least one document.")
        app.status = "submitted"
        app.submitted_at = timezone.now()
        app.save()
        return Response(ApplicationSerializer(app).data)


class DecideViewSet(viewsets.GenericViewSet):
    queryset = Application.objects.none()
    serializer_class = DecisionSerializer
    permission_classes = [IsAdmin]

    def create(self, request, application_pk):
        app = get_object_or_404(visible_applications(request.user), pk=application_pk)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if app.status != "submitted":
            raise ValidationError("Only submitted applications can be decided.")
        app.status = serializer.validated_data["decision"]
        app.review_note = serializer.validated_data.get("note", "")
        app.save()
        return Response(ApplicationSerializer(app).data)