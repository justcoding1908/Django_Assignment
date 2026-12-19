from rest_framework import serializers

from .models import Doctor


class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = [
            "id", "name", "specialization", "email", "phone",
            "experience_years", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
        # The unique email rule from the model is turned into a 400 error automatically.

    def validate_experience_years(self, value):
        if value > 80:
            raise serializers.ValidationError("Enter a realistic number of years.")
        return value
