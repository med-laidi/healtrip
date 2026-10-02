from django.contrib import admin
from .models import Hospital


@admin.register(Hospital)
class HospitalAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'city', 'emergency_available', 'short_adress')
    list_filter = ('city', 'emergency_available')
    search_fields = ('name', 'city', 'address','country')   # obligatoire pour autocomplete_fields dans DoctorAdmin
    list_editable = ('emergency_available',)      # modifiable directement depuis la liste
    ordering = ('name',)

    @admin.display(description='Adresse')
    def short_adress(self, obj):
        return obj.address[:60] + ('…' if len(obj.address) > 60 else '')