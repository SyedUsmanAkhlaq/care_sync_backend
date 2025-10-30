from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone
from .managers import UserManager
import uuid


class User(AbstractBaseUser, PermissionsMixin):
    """Base user model with common fields for all user types"""
    
    ROLE_CHOICES = [
        ('patient', 'Patient'),
        ('doctor', 'Doctor'),
        ('admin', 'Admin'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    date_joined = models.DateTimeField(default=timezone.now)
    last_login = models.DateTimeField(null=True, blank=True)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'role']
    
    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-date_joined']
    
    def __str__(self):
        return f"{self.email} ({self.get_role_display()})"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    def get_short_name(self):
        return self.first_name

    @property
    def is_patient(self):
        return self.role == 'patient'
        
    @property
    def is_doctor(self):
        return self.role == 'doctor'
        
    @property
    def is_admin(self):
        return self.role == 'admin'


class Patient(models.Model):
    """Patient-specific profile extending base User"""
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient_profile')
    
    BLOOD_GROUP_CHOICES = [
        ('A+', 'A+'),
        ('A-', 'A-'),
        ('B+', 'B+'),
        ('B-', 'B-'),
        ('AB+', 'AB+'),
        ('AB-', 'AB-'),
        ('O+', 'O+'),
        ('O-', 'O-'),
    ]

    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]

    # Personal Information
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)
    date_of_birth = models.DateField(blank=True, null=True)

    # Medical Information
    blood_group = models.CharField(max_length=10, choices=BLOOD_GROUP_CHOICES, blank=True, null=True)
    weight = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, help_text='Weight in kg')
    height = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, help_text='Height in cm')
    allergies = models.TextField(blank=True, help_text='List of allergies')
    medical_condition = models.TextField(blank=True, help_text='Chronic condition, if any')

    # Emergency Contact
    emergency_contact_name = models.CharField(max_length=50, blank=True)
    emergency_contact_phone = models.CharField(max_length=15, blank=True)
    emergency_contact_relationship = models.CharField(max_length=50, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'patients'
        verbose_name = 'Patient'
        verbose_name_plural = 'Patients'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'Patient: {self.user.get_full_name()}'

    def get_age(self):
        """Calculate patient's age from date of birth"""
        if not self.date_of_birth:
            return None
        from datetime import date
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )


class Doctor(models.Model):
    """Doctor-specific profile extending base User"""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile')

    # Professional information - allow blank/null for initial registration
    specialization = models.CharField(max_length=100, blank=True)
    license_number = models.CharField(max_length=50, unique=True, null=True, blank=True)
    years_of_experience = models.PositiveIntegerField(default=0)
    qualification = models.CharField(max_length=200, blank=True, help_text="e.g., MBBS, MD")

    # Biography
    bio = models.TextField(blank=True, help_text="Professional biography")

    # Consultation fees - allow null/blank for initial registration
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    online_consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Availability
    is_available_online = models.BooleanField(default=False)
    is_available_inperson = models.BooleanField(default=False)
    
    # Verification (auto-verified since admin adds them)
    is_verified = models.BooleanField(default=False, help_text="Admin verification status")
    verification_date = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'doctors'
        verbose_name = 'Doctor'
        verbose_name_plural = 'Doctors'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Dr. {self.user.get_full_name()} - {self.specialization}"



class PasswordReset(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='password_resets')
    otp = models.CharField(max_length=4)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    class Meta:
        db_table = 'password_resets'
        verbose_name = 'Password Reset'
        verbose_name_plural = 'Password Resets'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Password Reset for {self.user.get_full_name()}"

    def is_expired(self):

        from datetime import timedelta
        from django.utils import timezone

        expiry_time = self.created_at + timedelta(minutes=10)
        return timezone.now() > expiry_time

        
