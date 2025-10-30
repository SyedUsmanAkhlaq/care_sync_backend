from django.contrib import admin
from .models import DoctorAvailability
from users.models import Doctor

@admin.register(DoctorAvailability)
class DoctorAvailabilityAdmin(admin.ModelAdmin):
    list_display = [
        'doctor_name',
        'day_of_week_display',
        'start_time',
        'end_time',
        'slot_duration',
        'consultation_type',
        'is_active'
    ]
    list_filter = ['day_of_week', 'consultation_type', 'is_active', 'doctor__is_verified']
    search_fields = ['doctor__user__first_name', 'doctor__user__last_name']

    # Explicitly define which fields to show in the form
    fields = ['doctor', 'day_of_week', 'start_time', 'end_time', 'slot_duration', 'consultation_type', 'is_active']

    # Use raw_id_fields for better performance with many doctors
    # raw_id_fields = ['doctor']

    def doctor_name(self, obj):
        return obj.doctor.user.get_full_name()
    doctor_name.short_description = 'Doctor'

    def day_of_week_display(self, obj):
        return obj.get_day_of_week_display()
    day_of_week_display.short_description = 'Day'

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Customize the doctor dropdown to show all doctors with better labeling"""
        if db_field.name == "doctor":
            # Get all doctors and display them properly
            kwargs["queryset"] = Doctor.objects.select_related('user').all()
        return super().formfield_for_foreignkey(db_field, request, **kwargs)
