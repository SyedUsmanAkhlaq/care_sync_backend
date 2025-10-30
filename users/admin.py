from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Patient, Doctor


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin configuration for User model"""

    list_display = ['email', 'first_name', 'last_name', 'role', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active', 'is_staff']
    search_fields = ['email', 'first_name', 'last_name', 'phone']
    ordering = ['-date_joined']

    fieldsets = (
        ('Authentication', {
            'fields': ('email', 'password')
        }),
        ('Personal Info', {
            'fields': ('first_name', 'last_name', 'phone', 'profile_picture')
        }),
        ('Role & Permissions', {
            'fields': ('role', 'is_active', 'is_staff', 'is_superuser')
        }),
        ('Important Dates', {
            'fields': ('date_joined', 'last_login')
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'first_name', 'last_name', 'phone', 'role'),
        }),
    )

    readonly_fields = ['date_joined', 'last_login']


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    """Admin configuration for Patient model"""

    list_display = ['get_patient_name', 'get_email', 'gender', 'blood_group', 'date_of_birth', 'created_at']
    list_filter = ['gender', 'blood_group', 'created_at']
    search_fields = ['user__email', 'user__first_name', 'user__last_name']
    ordering = ['-created_at']

    fieldsets = (
        ('User Info', {
            'fields': ('user',)
        }),
        ('Personal Information', {
            'fields': ('gender', 'date_of_birth')
        }),
        ('Medical Information', {
            'fields': ('blood_group', 'weight', 'height', 'allergies', 'medical_condition')
        }),
        ('Emergency Contact', {
            'fields': ('emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relationship')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )

    readonly_fields = ['created_at', 'updated_at']

    def get_patient_name(self, obj):
        return obj.user.get_full_name()
    get_patient_name.short_description = 'Patient Name'

    def get_email(self, obj):
        return obj.user.email
    get_email.short_description = 'Email'


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    """Admin configuration for Doctor model"""

    list_display = ['get_doctor_name', 'get_email', 'specialization', 'license_number',
                   'years_of_experience', 'is_verified', 'created_at']
    list_filter = ['is_verified', 'specialization', 'is_available_online', 'is_available_inperson', 'created_at']
    search_fields = ['user__email', 'user__first_name', 'user__last_name', 'license_number', 'specialization']
    ordering = ['-created_at']

    fieldsets = (
        ('User Info', {
            'fields': ('user',)
        }),
        ('Professional Information', {
            'fields': ('specialization', 'license_number', 'years_of_experience', 'qualification', 'bio')
        }),
        ('Consultation Fees', {
            'fields': ('consultation_fee', 'online_consultation_fee')
        }),
        ('Availability', {
            'fields': ('is_available_online', 'is_available_inperson')
        }),
        ('Verification', {
            'fields': ('is_verified', 'verification_date')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )

    readonly_fields = ['created_at', 'updated_at']

    actions = ['verify_doctors', 'unverify_doctors']

    def get_doctor_name(self, obj):
        return f"Dr. {obj.user.get_full_name()}"
    get_doctor_name.short_description = 'Doctor Name'

    def get_email(self, obj):
        return obj.user.email
    get_email.short_description = 'Email'

    def verify_doctors(self, request, queryset):
        """Bulk action to verify selected doctors"""
        from django.utils import timezone
        updated = queryset.update(is_verified=True, verification_date=timezone.now())
        self.message_user(request, f'{updated} doctor(s) successfully verified.')
    verify_doctors.short_description = 'Verify selected doctors'

    def unverify_doctors(self, request, queryset):
        """Bulk action to unverify selected doctors"""
        updated = queryset.update(is_verified=False, verification_date=None)
        self.message_user(request, f'{updated} doctor(s) successfully unverified.')
    unverify_doctors.short_description = 'Unverify selected doctors'
