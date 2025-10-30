from django.db import models
from django.core.exceptions import ValidationError
from django.db.models import Q
from users.models import Doctor, Patient
import uuid


class DoctorAvailability(models.Model):
    """
    Stores a doctor's recurring weekly schedule.
    Each record represents one time block in the week.
    """

    DAYS_OF_WEEK = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]

    CONSULTATION_TYPES = [
        ('online', 'Online'),
        ('in_person', 'In-Person')
    ]

    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='availabilities')
    day_of_week = models.IntegerField(choices=DAYS_OF_WEEK)
    start_time = models.TimeField()
    end_time = models.TimeField()
    slot_duration = models.IntegerField(
        default=30,
        help_text="Duration of each appointment slot in minutes"
    )
    consultation_type = models.CharField(choices=CONSULTATION_TYPES, max_length=20)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Doctor Availabilities"
        ordering = ['day_of_week', 'start_time']

    def __str__(self):
        return f"{self.doctor.user.get_full_name()} - {self.get_day_of_week_display()} {self.start_time}-{self.end_time}"

    def clean(self):
        """
        Validate the availability data before saving.
        This runs automatically when using Django forms/admin or DRF serializers.
        """
        errors = {}

        # Validation 1: End time must be after start time
        if self.start_time and self.end_time:
            if self.end_time <= self.start_time:
                errors['end_time'] = "End time must be after start time"

        # Validation 2: Slot duration must be positive
        if self.slot_duration and self.slot_duration <= 0:
            errors['slot_duration'] = "Slot duration must be greater than 0"

        # Validation 3: Check if doctor offers this consultation type
        if self.consultation_type and self.doctor_id:
            if self.consultation_type == 'online' and not self.doctor.is_available_online:
                errors['consultation_type'] = "Doctor does not offer online consultations"

            if self.consultation_type == 'in_person' and not self.doctor.is_available_inperson:
                errors['consultation_type'] = "Doctor does not offer in-person consultations"

        # Validation 4: Check for overlapping schedules
        if self.day_of_week is not None and self.start_time and self.end_time and self.doctor_id:
            # Find overlapping availabilities for same doctor, day, and consultation type
            overlapping = DoctorAvailability.objects.filter(
                doctor=self.doctor,
                day_of_week=self.day_of_week,
                consultation_type=self.consultation_type,
                is_active=True
            ).filter(
                # Overlap condition: new slot overlaps with existing slot
                Q(start_time__lt=self.end_time) & Q(end_time__gt=self.start_time)
            )

            # Exclude self when updating (not creating new)
            if self.pk:  # pk exists = updating existing record
                overlapping = overlapping.exclude(pk=self.pk)

            if overlapping.exists():
                errors['start_time'] = f"This schedule overlaps with existing availability on {self.get_day_of_week_display()}"

        # Raise all errors at once
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        """
        Override save to ensure validation runs.
        """
        self.full_clean()  # Calls clean() method
        super().save(*args, **kwargs)


class Appointment(models.Model):
    """
    Stores actual appointment bookings between doctors and patients.
    Each appointment represents a specific time slot on a specific date.
    """

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    CONSULTATION_TYPES = [
        ('online', 'Online'),
        ('in_person', 'In-Person')
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    consultation_type = models.CharField(choices=CONSULTATION_TYPES, max_length=20)
    status = models.CharField(choices=STATUS_CHOICES, max_length=20, default='pending')

    # Additional information
    reason = models.TextField(blank=True, help_text="Reason for appointment")
    notes = models.TextField(blank=True, help_text="Doctor's notes (added after appointment)")

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Appointments"
        ordering = ['date', 'start_time']
        indexes = [
            models.Index(fields=['doctor', 'date', 'status']),
            models.Index(fields=['patient', 'date', 'status']),
        ]

    def __str__(self):
        return f"{self.patient.user.get_full_name()} -> Dr. {self.doctor.user.get_full_name()} on {self.date} at {self.start_time}"

    def clean(self):
        """
        Validate appointment data before saving.
        """
        from datetime import date as dt_date
        errors = {}

        # Validation 1: End time must be after start time
        if self.start_time and self.end_time:
            if self.end_time <= self.start_time:
                errors['end_time'] = "End time must be after start time"

        # Validation 2: Date cannot be in the past
        if self.date:
            today = dt_date.today()
            if self.date < today:
                errors['date'] = "Cannot book appointments for past dates"

        # Validation 3: Check if doctor offers this consultation type
        if self.consultation_type and self.doctor_id:
            if self.consultation_type == 'online' and not self.doctor.is_available_online:
                errors['consultation_type'] = "Doctor does not offer online consultations"

            if self.consultation_type == 'in_person' and not self.doctor.is_available_inperson:
                errors['consultation_type'] = "Doctor does not offer in-person consultations"

        # Validation 4: Check if the time slot falls within doctor's availability
        if self.date and self.start_time and self.end_time and self.doctor_id:
            day_of_week = self.date.weekday()  # Monday=0, Sunday=6

            availability = DoctorAvailability.objects.filter(
                doctor=self.doctor,
                day_of_week=day_of_week,
                consultation_type=self.consultation_type,
                is_active=True,
                start_time__lte=self.start_time,
                end_time__gte=self.end_time
            ).first()

            if not availability:
                errors['start_time'] = f"Doctor is not available at this time on {self.date.strftime('%A')}"

        # Validation 5: Check for double-booking (prevent overlapping appointments)
        if self.date and self.start_time and self.end_time and self.doctor_id:
            # Find overlapping appointments for same doctor and date
            overlapping = Appointment.objects.filter(
                doctor=self.doctor,
                date=self.date,
                status__in=['pending', 'confirmed']  # Only check active appointments
            ).filter(
                # Overlap condition: new appointment overlaps with existing
                Q(start_time__lt=self.end_time) & Q(end_time__gt=self.start_time)
            )

            # Exclude self when updating
            if self.pk:
                overlapping = overlapping.exclude(pk=self.pk)

            if overlapping.exists():
                errors['start_time'] = "This time slot is already booked"

        # Raise all errors at once
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        """
        Override save to ensure validation runs.
        """
        self.full_clean()
        super().save(*args, **kwargs)
