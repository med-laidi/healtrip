from django.contrib import admin
from .models import Speciality, Doctor


@admin.register(Speciality)
class SpecialityAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'short_description')
    search_fields = ('name', 'description')
    ordering = ('name',)

    @admin.display(description='Description')
    def short_description(self, obj):
        return obj.description[:60] + ('…' if len(obj.description) > 60 else '')


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'speciality', 'hospital')
    list_filter = ('speciality', 'hospital', 'hospital__city')
    search_fields = ('name', 'speciality__name', 'hospital__name')
    autocomplete_fields = ('speciality', 'hospital')
    list_select_related = ('speciality', 'hospital')  # optimise les requêtes SQL
    ordering = ('name',)

    fieldsets = (
        ('Informations personnelles', {
            'fields': ('name',)
        }),
        ('Affectation', {
            'fields': ('speciality', 'hospital')
        }),
    )