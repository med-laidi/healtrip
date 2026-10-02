from rest_framework import serializers
from .models import Speciality, Doctor


class SpecialitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Speciality
        fields = ['id', 'name', 'description']


class DoctorSerializer(serializers.ModelSerializer):
    # Champs en lecture seule pour afficher les infos liées
    Speciality_name = serializers.CharField(source='Speciality.name', read_only=True)
    hospital_name = serializers.CharField(source='hospital.name', read_only=True)

    class Meta:
        model = Doctor
        fields = [
            'id',
            'name',
            'Speciality',
            'Speciality_name',
            'hospital',
            'hospital_name',
        ]
        read_only_fields = ['id', 'Speciality_name', 'hospital_name']