from rest_framework import serializers
from .models import Application, Document
from apps.businesses.models import Business
from .validators import validate_form_data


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

    def __init__(self, *args, **kwargs): # Makes sure every application is based on the owners business no seeing all the businesses in the db
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            self.fields["business"].queryset = Business.objects.filter(owner=request.user)

    def validate_form_data(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("form_data must be a JSON object.")
        return value


class DecisionSerializer(serializers.Serializer):
    decision = serializers.ChoiceField(choices=["approved", "rejected", "changes_requested"])
    note = serializers.CharField(required=False, allow_blank=True)

class EmptySerializer(serializers.Serializer):
    pass  # submit has no input, just a POST button