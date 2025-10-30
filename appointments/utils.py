"""
Utility functions for appointment management.
"""

from datetime import datetime, timedelta, date as dt_date
from typing import List, Dict
from .models import DoctorAvailability, Appointment


def get_available_slots(doctor, date, consultation_type) -> List[Dict]:
    """
    Calculate available time slots for a doctor on a specific date.

    This function:
    1. Finds the doctor's availability rule for the given day of week
    2. Generates all possible time slots based on slot_duration
    3. Checks which slots are already booked
    4. Returns a list of slots with availability status

    Args:
        doctor: Doctor instance
        date: datetime.date object or date string (YYYY-MM-DD)
        consultation_type: str ('online' or 'in_person')

    Returns:
        list: List of dictionaries with format:
              [{'start_time': '09:00:00', 'end_time': '09:30:00', 'is_available': True}, ...]
              Returns empty list if doctor has no availability for that day.

    Example:
        >>> from users.models import Doctor
        >>> from datetime import date
        >>> doctor = Doctor.objects.first()
        >>> slots = get_available_slots(doctor, date(2025, 11, 4), 'online')
        >>> print(slots[0])
        {'start_time': '09:00:00', 'end_time': '09:30:00', 'is_available': True}
    """

    # Convert string date to date object if needed
    if isinstance(date, str):
        date = datetime.strptime(date, '%Y-%m-%d').date()

    # Get day of week (0=Monday, 6=Sunday)
    day_of_week = date.weekday()

    # Find doctor's availability for this day and consultation type
    availability = DoctorAvailability.objects.filter(
        doctor=doctor,
        day_of_week=day_of_week,
        consultation_type=consultation_type,
        is_active=True
    ).first()

    # If no availability found, return empty list
    if not availability:
        return []

    # Generate all possible time slots
    slots = []
    current_time = datetime.combine(date, availability.start_time)
    end_datetime = datetime.combine(date, availability.end_time)
    slot_duration = timedelta(minutes=availability.slot_duration)

    while current_time + slot_duration <= end_datetime:
        slot_start = current_time.time()
        slot_end = (current_time + slot_duration).time()

        slots.append({
            'start_time': slot_start.strftime('%H:%M:%S'),
            'end_time': slot_end.strftime('%H:%M:%S'),
            'is_available': True  # Default to available, will update next
        })

        current_time += slot_duration

    # Query all booked appointments for this doctor on this date
    # Only consider pending and confirmed appointments (not cancelled or completed)
    booked_appointments = Appointment.objects.filter(
        doctor=doctor,
        date=date,
        consultation_type=consultation_type,
        status__in=['pending', 'confirmed']
    ).values_list('start_time', 'end_time')

    # Convert to set of time ranges for efficient lookup
    booked_slots = set()
    for start, end in booked_appointments:
        booked_slots.add((start, end))

    # Mark slots as unavailable if they're booked
    for slot in slots:
        slot_start = datetime.strptime(slot['start_time'], '%H:%M:%S').time()
        slot_end = datetime.strptime(slot['end_time'], '%H:%M:%S').time()

        # Check if this slot overlaps with any booked appointment
        for booked_start, booked_end in booked_slots:
            # Check for any overlap
            if (slot_start < booked_end and slot_end > booked_start):
                slot['is_available'] = False
                break

    return slots


def validate_appointment_date(date) -> tuple:
    """
    Validate if an appointment date is valid (not in the past).

    Args:
        date: datetime.date object or string (YYYY-MM-DD)

    Returns:
        tuple: (is_valid: bool, error_message: str or None)

    Example:
        >>> from datetime import date, timedelta
        >>> is_valid, error = validate_appointment_date(date.today() + timedelta(days=1))
        >>> print(is_valid)
        True
    """

    # Convert string to date object if needed
    if isinstance(date, str):
        try:
            date = datetime.strptime(date, '%Y-%m-%d').date()
        except ValueError:
            return False, "Invalid date format. Use YYYY-MM-DD"

    today = dt_date.today()

    if date < today:
        return False, "Cannot book appointments for past dates"

    return True, None
