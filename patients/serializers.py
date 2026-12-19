from rest_framework import serializers

from .models import Patient


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = [
            "id", "name", "age", "gender", "address",
            "medical_history", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_age(self, value):
        if value > 150:
            raise serializers.ValidationError("Enter a realistic age.")
        return value

    def validate_gender(self, value):
        value = value.strip().lower()
        if value not in ("male", "female", "other"):
            raise serializers.ValidationError("Gender must be male, female or other.")
        return value
