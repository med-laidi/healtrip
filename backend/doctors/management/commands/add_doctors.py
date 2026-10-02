from django.core.management.base import BaseCommand
from doctors.models import Doctor, Speciality
from hospitals.models import Hospital


class Command(BaseCommand):
    help = 'Seed doctors into the database'

    def handle(self, *args, **options):
        doctors = [
            {
                "name": "Dr. Ahmed Al-Qahtani",
                "specialty": "Cardiology",
                "hospital": "Riyadh Care Hospital",
            },
            {
                "name": "Dr. Sara Al-Harbi",
                "specialty": "Neurology",
                "hospital": "Riyadh Care Hospital",
            },
            {
                "name": "Dr. Mohammed Al-Otaibi",
                "specialty": "General Medicine",
                "hospital": "Jeddah Medical Center",
            },
            {
                "name": "Dr. Emily Johnson",
                "specialty": "Internal Medicine",
                "hospital": "Jeddah Medical Center",
                "languages": ["English", "Arabic"],
            },
            {
                "name": "Dr. Khalid Al-Dosari",
                "specialty": "Orthopedics",
                "hospital": "Dammam Specialist Hospital",
            },
            {
                "name": "Dr. Noura Al-Shehri",
                "specialty": "General Medicine",
                "hospital": "Makkah Health Center",
            },
        ]

        for doctor_data in doctors:
            # --- Speciality ---
            speciality, _ = Speciality.objects.get_or_create(
                name=doctor_data["specialty"]
            )

            # --- Hospital (safer than .get()) ---
            try:
                hospital = Hospital.objects.get(name=doctor_data["hospital"])
            except Hospital.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(
                        f"Hospital '{doctor_data['hospital']}' not found. "
                        f"Skipping Dr. {doctor_data['name']}."
                    )
                )
                continue

            # --- Doctor ---
            doctor, created = Doctor.objects.get_or_create(
                name=doctor_data["name"],
                defaults={
                    "speciality": speciality,
                    "hospital": hospital,
                },
            )

            # --- Languages (optional, only if field exists) ---
            languages = doctor_data.get("languages")
            if languages and hasattr(doctor, "languages"):
                # Works whether `languages` is M2M, JSONField, or ArrayField
                if hasattr(doctor.languages, "set"):
                    # ManyToManyField
                    doctor.languages.set(languages)
                else:
                    # JSONField / ArrayField / simple field
                    doctor.languages = languages
                    doctor.save(update_fields=["languages"])

            if created:
                self.stdout.write(
                    self.style.SUCCESS(f"Doctor '{doctor.name}' added successfully.")
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f"Doctor '{doctor.name}' already exists.")
                )