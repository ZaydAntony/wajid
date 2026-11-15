from rest_framework import serializers
from .models import Application, Document


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ["id", "name", "file", "uploaded_at"]


class ApplicationSerializer(serializers.ModelSerializer):
    documents = DocumentSerializer(many=True, read_only=True)

    class Meta:
        model = Application
        fields = ["id", "business", "category", "status", "form_data",
                  "documents", "review_note", "submitted_at", "created_at"]
        read_only_fields = ["status", "review_note", "submitted_at"]