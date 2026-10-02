from rest_framework import serializers
from .models import Hospital


class HospitalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hospital
        fields = [
            'id',
            'name',
            'city',
            'address',
            'emergency_available',
            'is_active',
        ]
        read_only_fields = ['id']