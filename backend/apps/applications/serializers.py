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


class DecisionSerializer(serializers.Serializer):
    decision = serializers.ChoiceField(choices=["approved", "rejected", "changes_requested"])
    note = serializers.CharField(required=False, allow_blank=True)




class EmptySerializer(serializers.Serializer):
    pass  # submit has no input, just a POST button