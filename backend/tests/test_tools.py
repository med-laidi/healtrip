import pytest

from doctors.models import Doctor, Speciality
from hospitals.models import Hospital
from ai_agent.tools import (
    search_doctors,
    search_hospitals,
    get_doctor_details,
    get_hospital_details,
)


@pytest.mark.django_db
def test_search_doctors():
    speciality = Speciality.objects.create(
        name="General Medicine",
        description="General medical care",
    )

    hospital = Hospital.objects.create(
        name="Test Hospital",
        city="Riyadh",
        country="Saudi Arabia",
        address="Test Address",
        is_active=True,
    )

    doctor = Doctor.objects.create(
        name="Dr Test",
        speciality=speciality,
        hospital=hospital,
        is_active=True,
    )

    result = search_doctors(
        speciality="General Medicine",
    )

    assert len(result) == 1
    assert result[0]["id"] == doctor.id
    assert result[0]["name"] == "Dr Test"
    assert result[0]["speciality"] == "General Medicine"
    assert result[0]["hospital"] == "Test Hospital"
    assert result[0]["city"] == "Riyadh"


@pytest.mark.django_db
def test_search_doctors_by_city():
    speciality = Speciality.objects.create(
        name="Cardiology",
        description="Heart and cardiovascular medicine",
    )

    hospital = Hospital.objects.create(
        name="Riyadh Hospital",
        city="Riyadh",
        country="Saudi Arabia",
        address="Riyadh Address",
        is_active=True,
    )

    doctor = Doctor.objects.create(
        name="Dr Cardio",
        speciality=speciality,
        hospital=hospital,
        is_active=True,
    )

    result = search_doctors(
        city="Riyadh",
    )

    assert len(result) == 1
    assert result[0]["id"] == doctor.id
    assert result[0]["name"] == "Dr Cardio"


@pytest.mark.django_db
def test_search_doctors_by_speciality_and_city():
    speciality = Speciality.objects.create(
        name="Cardiology",
        description="Heart and cardiovascular medicine",
    )

    hospital = Hospital.objects.create(
        name="Riyadh Hospital",
        city="Riyadh",
        country="Saudi Arabia",
        address="Riyadh Address",
        is_active=True,
    )

    doctor = Doctor.objects.create(
        name="Dr Cardio",
        speciality=speciality,
        hospital=hospital,
        is_active=True,
    )

    result = search_doctors(
        speciality="Cardiology",
        city="Riyadh",
    )

    assert len(result) == 1
    assert result[0]["id"] == doctor.id


@pytest.mark.django_db
def test_search_doctors_returns_empty_when_no_match():
    result = search_doctors(
        speciality="Cardiology",
        city="Riyadh",
    )

    assert result == []


@pytest.mark.django_db
def test_search_doctors_ignores_inactive_doctors():
    speciality = Speciality.objects.create(
        name="General Medicine",
        description="General medical care",
    )

    hospital = Hospital.objects.create(
        name="Test Hospital",
        city="Riyadh",
        country="Saudi Arabia",
        address="Test Address",
        is_active=True,
    )

    Doctor.objects.create(
        name="Inactive Doctor",
        speciality=speciality,
        hospital=hospital,
        is_active=False,
    )

    result = search_doctors(
        speciality="General Medicine",
    )

    assert result == []


@pytest.mark.django_db
def test_search_hospitals():
    hospital = Hospital.objects.create(
        name="Test Hospital",
        city="Riyadh",
        country="Saudi Arabia",
        address="Test Address",
        emergency_available=True,
        phone="0500000000",
        is_active=True,
    )

    result = search_hospitals(
        city="Riyadh",
    )

    assert len(result) == 1
    assert result[0]["id"] == hospital.id
    assert result[0]["name"] == "Test Hospital"
    assert result[0]["city"] == "Riyadh"
    assert result[0]["country"] == "Saudi Arabia"
    assert result[0]["address"] == "Test Address"
    assert result[0]["emergency_available"] is True


@pytest.mark.django_db
def test_search_hospitals_by_speciality():
    speciality = Speciality.objects.create(
        name="Cardiology",
        description="Heart and cardiovascular medicine",
    )

    hospital = Hospital.objects.create(
        name="Cardiology Hospital",
        city="Riyadh",
        country="Saudi Arabia",
        address="Test Address",
        is_active=True,
    )

    Doctor.objects.create(
        name="Dr Cardio",
        speciality=speciality,
        hospital=hospital,
        is_active=True,
    )

    result = search_hospitals(
        speciality="Cardiology",
    )

    assert len(result) == 1
    assert result[0]["id"] == hospital.id
    assert result[0]["name"] == "Cardiology Hospital"


@pytest.mark.django_db
def test_search_hospitals_returns_empty_when_no_match():
    result = search_hospitals(
        city="Riyadh",
    )

    assert result == []


@pytest.mark.django_db
def test_search_hospitals_ignores_inactive_hospitals():
    Hospital.objects.create(
        name="Inactive Hospital",
        city="Riyadh",
        country="Saudi Arabia",
        address="Test Address",
        is_active=False,
    )

    result = search_hospitals(
        city="Riyadh",
    )

    assert result == []


@pytest.mark.django_db
def test_get_doctor_details():
    speciality = Speciality.objects.create(
        name="General Medicine",
        description="General medical care",
    )

    hospital = Hospital.objects.create(
        name="Test Hospital",
        city="Riyadh",
        country="Saudi Arabia",
        address="Test Address",
        is_active=True,
    )

    doctor = Doctor.objects.create(
        name="Dr Test",
        speciality=speciality,
        hospital=hospital,
        is_active=True,
    )

    result = get_doctor_details(
        doctor_id=doctor.id,
    )

    assert result is not None
    assert result["id"] == doctor.id
    assert result["name"] == "Dr Test"
    assert result["speciality"] == "General Medicine"

    assert result["hospital"]["id"] == hospital.id
    assert result["hospital"]["name"] == "Test Hospital"
    assert result["hospital"]["city"] == "Riyadh"
    assert result["hospital"]["address"] == "Test Address"


@pytest.mark.django_db
def test_get_doctor_details_not_found():
    result = get_doctor_details(
        doctor_id=999999,
    )

    assert result is None


@pytest.mark.django_db
def test_get_doctor_details_inactive_doctor():
    speciality = Speciality.objects.create(
        name="General Medicine",
        description="General medical care",
    )

    hospital = Hospital.objects.create(
        name="Test Hospital",
        city="Riyadh",
        country="Saudi Arabia",
        address="Test Address",
        is_active=True,
    )

    doctor = Doctor.objects.create(
        name="Inactive Doctor",
        speciality=speciality,
        hospital=hospital,
        is_active=False,
    )

    result = get_doctor_details(
        doctor_id=doctor.id,
    )

    assert result is None


@pytest.mark.django_db
def test_get_hospital_details():
    hospital = Hospital.objects.create(
        name="Test Hospital",
        city="Riyadh",
        country="Saudi Arabia",
        address="Test Address",
        emergency_available=True,
        phone="0500000000",
        is_active=True,
    )

    result = get_hospital_details(
        hospital_id=hospital.id,
    )

    assert result is not None
    assert result["id"] == hospital.id
    assert result["name"] == "Test Hospital"
    assert result["city"] == "Riyadh"
    assert result["country"] == "Saudi Arabia"
    assert result["address"] == "Test Address"
    assert result["emergency_available"] is True
    assert result["phone"] == "0500000000"


@pytest.mark.django_db
def test_get_hospital_details_not_found():
    result = get_hospital_details(
        hospital_id=999999,
    )

    assert result is None


@pytest.mark.django_db
def test_get_hospital_details_inactive_hospital():
    hospital = Hospital.objects.create(
        name="Inactive Hospital",
        city="Riyadh",
        country="Saudi Arabia",
        address="Test Address",
        is_active=False,
    )

    result = get_hospital_details(
        hospital_id=hospital.id,
    )

    assert result is None

