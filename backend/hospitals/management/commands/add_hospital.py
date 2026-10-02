from django.core.management.base import BaseCommand
from hospitals.models import Hospital


class Command(BaseCommand):
    help = 'Seed hospitals into the database'

    def handle(self, *args, **options):
        hospitals = [
            {
                "name": "Riyadh Care Hospital",
                "city": "Riyadh",
                "country": "Saudi Arabia",
                "address": "King Fahd Road, Riyadh, Saudi Arabia",
                "emergency_available": True,
            },
            {
                "name": "Jeddah Medical Center",
                "city": "Jeddah",
                "country": "Saudi Arabia",
                "address": "Prince Sultan Road, Jeddah, Saudi Arabia",
                "emergency_available": True,
            },
            {
                "name": "Dammam Specialist Hospital",
                "city": "Dammam",
                "country": "Saudi Arabia",
                "address": "King Saud Street, Dammam, Saudi Arabia",
                "emergency_available": True,
            },
            {
                "name": "Makkah Health Center",
                "city": "Makkah",
                "country": "Saudi Arabia",
                "address": "Al Aziziyah, Makkah, Saudi Arabia",
                "emergency_available": True,
            },
        ]

        for hospital_data in hospitals:
            hospital, created = Hospital.objects.get_or_create(
                name=hospital_data["name"],
                defaults={
                    "city": hospital_data["city"],
                    "country": hospital_data["country"],
                    "address": hospital_data["address"],
                    "emergency_available": hospital_data["emergency_available"],
                },
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f"Hospital '{hospital.name}' added successfully.")
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f"Hospital '{hospital.name}' already exists.")
                )