from doctors.models import Doctor
from hospitals.models import Hospital


def search_doctors(
    speciality: str | None = None,
    city: str | None = None,
):
    queryset = Doctor.objects.filter(
        is_active=True
    ).select_related(
        "speciality",
        "hospital",
    )

    if speciality:
        queryset = queryset.filter(
            speciality__name__icontains=speciality
        )

    if city:
        queryset = queryset.filter(
            hospital__city__icontains=city
        )

    return [
        {
            "id": doctor.id,
            "name": doctor.name,
            "speciality": doctor.speciality.name,
            "hospital": doctor.hospital.name,
            "city": doctor.hospital.city,
        }
        for doctor in queryset[:10]
    ]


def search_hospitals(
    speciality: str | None = None,
    city: str | None = None,
):
    queryset = Hospital.objects.filter(
        is_active=True
    )

    if city:
        queryset = queryset.filter(
            city__icontains=city
        )

    if speciality:
        queryset = queryset.filter(
            doctors__speciality__name__icontains=speciality
        ).distinct()

    return [
        {
            "id": hospital.id,
            "name": hospital.name,
            "city": hospital.city,
            "country": hospital.country,
            "address": hospital.address,
            "emergency_available": hospital.emergency_available,
        }
        for hospital in queryset[:10]
    ]


def get_doctor_details(doctor_id: int):
    try:
        doctor = Doctor.objects.select_related(
            "speciality",
            "hospital",
        ).get(
            id=doctor_id,
            is_active=True,
        )
    except Doctor.DoesNotExist:
        return None

    return {
        "id": doctor.id,
        "name": doctor.name,
        "speciality": doctor.speciality.name,
        "hospital": {
            "id": doctor.hospital.id,
            "name": doctor.hospital.name,
            "city": doctor.hospital.city,
            "address": doctor.hospital.address,
        },
    }


def get_hospital_details(hospital_id: int):
    try:
        hospital = Hospital.objects.get(
            id=hospital_id,
            is_active=True,
        )
    except Hospital.DoesNotExist:
        return None

    return {
        "id": hospital.id,
        "name": hospital.name,
        "city": hospital.city,
        "country": hospital.country,
        "address": hospital.address,
        "emergency_available": hospital.emergency_available,
        "phone": hospital.phone,
    }