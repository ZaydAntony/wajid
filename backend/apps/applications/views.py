from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from apps.accounts.permissions import IsAdmin, IsBusiness
from .models import Application
from .serializers import ApplicationSerializer, DocumentSerializer


class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicationSerializer
    http_method_names = ["get", "post", "patch"]

    def get_queryset(self):
        user = self.request.user
        if user.role == "admin":
            return Application.objects.exclude(status="draft")
        return Application.objects.filter(business__owner=user)

    def get_permissions(self):
        if self.action == "decide":
            return [IsAdmin()]
        if self.action in ["create", "partial_update", "documents", "submit"]:
            return [IsBusiness()]
        return [IsAuthenticated()]

    def check_editable(self, app):
        if app.status not in ["draft", "changes_requested"]:
            raise PermissionDenied("This application can't be edited right now.")

    def perform_create(self, serializer):
        if serializer.validated_data["business"].owner != self.request.user:
            raise PermissionDenied("Not your business.")
        serializer.save()

    def perform_update(self, serializer):
        app = serializer.instance
        self.check_editable(app)
        # business and category can't be changed after creation
        serializer.save(business=app.business, category=app.category)

    @action(detail=True, methods=["post"])
    def documents(self, request, pk=None):
        app = self.get_object()
        self.check_editable(app)
        serializer = DocumentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(application=app)
        return Response(serializer.data, status=201)

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        app = self.get_object()
        self.check_editable(app)
        if not app.form_data:
            raise ValidationError("Fill in the form first.")
        if not app.documents.exists():
            raise ValidationError("Upload at least one document.")
        app.status = "submitted"
        app.submitted_at = timezone.now()
        app.save()
        return Response(self.get_serializer(app).data)

    @action(detail=True, methods=["post"])
    def decide(self, request, pk=None):
        app = self.get_object()
        if app.status != "submitted":
            raise ValidationError("Only submitted applications can be decided.")
        decision = request.data.get("decision")
        if decision not in ["approved", "rejected", "changes_requested"]:
            raise ValidationError("Invalid decision.")
        app.status = decision
        app.review_note = request.data.get("note", "")
        app.save()
        return Response(self.get_serializer(app).data) 

    