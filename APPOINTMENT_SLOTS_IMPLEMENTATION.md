# Appointment Slots Implementation Guide

## Overview

This document describes the implementation of the available slots calculation functionality for the CareSync appointment booking system.

## What Was Implemented

### 1. Appointment Model (`appointments/models.py`)
A comprehensive Appointment model with the following features:

**Fields:**
- `id`: UUID primary key
- `doctor`: ForeignKey to Doctor
- `patient`: ForeignKey to Patient
- `date`: Date of the appointment
- `start_time`, `end_time`: Time range for the appointment
- `consultation_type`: 'online' or 'in_person'
- `status`: 'pending', 'confirmed', 'completed', or 'cancelled'
- `reason`: Patient's reason for appointment
- `notes`: Doctor's notes after appointment

**Validations:**
- End time must be after start time
- Date cannot be in the past
- Doctor must offer the selected consultation type
- Time slot must fall within doctor's availability
- Prevents double-booking (no overlapping appointments)

### 2. Utility Functions (`appointments/utils.py`)

#### `get_available_slots(doctor, date, consultation_type)`
Calculates available time slots for a doctor on a specific date.

**Algorithm:**
1. Gets the day of week from the date
2. Finds the doctor's availability rule for that day and consultation type
3. Generates all possible time slots based on `slot_duration`
4. Queries existing appointments for that doctor/date/consultation_type
5. Marks slots as available/unavailable based on bookings
6. Returns list of slot dictionaries

**Return Format:**
```python
[
    {
        'start_time': '09:00:00',
        'end_time': '09:30:00',
        'is_available': True
    },
    {
        'start_time': '09:30:00',
        'end_time': '10:00:00',
        'is_available': False  # Already booked
    }
]
```

#### `validate_appointment_date(date)`
Validates if an appointment date is valid (not in the past).

**Returns:** `(is_valid: bool, error_message: str or None)`

### 3. Serializers (`appointments/serializers.py`)

#### `AvailableSlotSerializer`
Serializes individual time slots with availability status.

#### `DoctorInfoSerializer`
Simplified doctor information for responses (id, name, specialization).

#### `AvailableSlotsResponseSerializer`
Complete response for available slots endpoint with doctor info, date, and slots.

#### `AppointmentSerializer`
Full serializer for Appointment model with:
- Auto-populated patient field (from logged-in user)
- Read-only display fields (doctor_name, patient_name, status_display)
- Django ValidationError to DRF ValidationError conversion

### 4. ViewSet and Endpoints (`appointments/views.py`)

#### `AppointmentViewSet`
Full CRUD operations for appointments with role-based access:
- **Patients**: See their own appointments
- **Doctors**: See appointments with them
- **Admins**: See all appointments

**Endpoints:**
- `GET /api/appointments/appointments/` - List appointments
- `POST /api/appointments/appointments/` - Create appointment
- `GET /api/appointments/appointments/{id}/` - Get specific appointment
- `PATCH /api/appointments/appointments/{id}/` - Update appointment
- `DELETE /api/appointments/appointments/{id}/` - Delete appointment

#### Custom Action: `available-slots`
**Endpoint:** `GET /api/appointments/appointments/available-slots/`

**Query Parameters:**
- `doctor_id` (required): Doctor's ID
- `date` (required): Date in YYYY-MM-DD format
- `consultation_type` (required): 'online' or 'in_person'

**Example Request:**
```
GET /api/appointments/appointments/available-slots/?doctor_id=1&date=2025-11-04&consultation_type=online
Authorization: Bearer YOUR_TOKEN_HERE
```

**Example Response:**
```json
{
    "status_code": 200,
    "success": true,
    "data": {
        "doctor": {
            "id": 1,
            "name": "Dr. Jane Smith",
            "specialization": "Cardiology"
        },
        "date": "2025-11-04",
        "consultation_type": "online",
        "slots": [
            {
                "start_time": "09:00:00",
                "end_time": "09:30:00",
                "is_available": true
            },
            {
                "start_time": "09:30:00",
                "end_time": "10:00:00",
                "is_available": false
            }
        ]
    },
    "message": "Available slots retrieved successfully"
}
```

**Error Handling:**
- Missing required parameters (400)
- Invalid date format (400)
- Date in the past (400)
- Invalid consultation_type (400)
- Doctor not found (404)
- Doctor doesn't offer consultation type (400)
- No availability on specified day (404)

### 5. URL Configuration (`appointments/urls.py`)
Registered both ViewSets:
- `/api/appointments/availability/` - Doctor availability management
- `/api/appointments/appointments/` - Appointment management and slot checking

## How to Use

### Prerequisites
1. Doctor must have availability set up using `DoctorAvailability` model
2. Doctor must have `is_available_online` or `is_available_inperson` set to `True`
3. Users must be authenticated

### Workflow Example

#### 1. Doctor Sets Up Availability
```http
POST /api/appointments/availability/
Authorization: Bearer DOCTOR_TOKEN

{
  "day_of_week": 0,  // Monday
  "start_time": "09:00:00",
  "end_time": "17:00:00",
  "slot_duration": 30,
  "consultation_type": "online",
  "is_active": true
}
```

#### 2. Patient Checks Available Slots
```http
GET /api/appointments/appointments/available-slots/?doctor_id=1&date=2025-11-04&consultation_type=online
Authorization: Bearer PATIENT_TOKEN
```

#### 3. Patient Books an Available Slot
```http
POST /api/appointments/appointments/
Authorization: Bearer PATIENT_TOKEN

{
  "doctor": 1,
  "date": "2025-11-04",
  "start_time": "09:00:00",
  "end_time": "09:30:00",
  "consultation_type": "online",
  "reason": "Regular checkup"
}
```

#### 4. Doctor Views Appointments
```http
GET /api/appointments/appointments/
Authorization: Bearer DOCTOR_TOKEN
```

#### 5. Doctor Confirms Appointment
```http
PATCH /api/appointments/appointments/{appointment_id}/
Authorization: Bearer DOCTOR_TOKEN

{
  "status": "confirmed"
}
```

## Database Performance

### Optimizations Implemented:
1. **Database indexes** on frequently queried fields:
   - `(doctor, date, status)`
   - `(patient, date, status)`

2. **select_related()** in queries to prevent N+1 problems:
   ```python
   Appointment.objects.filter(...).select_related('doctor__user', 'patient__user')
   ```

3. **Efficient slot checking**: Single query to get all booked appointments, then mark slots in memory

## Testing

### Test Files Created:
1. `appointments/api_tests_appointments_slots.http` - Comprehensive HTTP tests for all endpoints

### Manual Testing:
```bash
# Test utility functions
python manage.py shell -c "
from appointments.utils import get_available_slots
from users.models import Doctor
from datetime import date

doctor = Doctor.objects.first()
slots = get_available_slots(doctor, date(2025, 11, 4), 'online')
print(slots)
"
```

## Key Features

### ✅ Implemented
- [x] Available slot calculation algorithm
- [x] Prevent double-booking
- [x] Date validation (no past dates)
- [x] Doctor availability checking
- [x] Consultation type validation
- [x] Role-based access control
- [x] Comprehensive error handling
- [x] Database performance optimization
- [x] Clean, documented code
- [x] HTTP test file for all endpoints

### Edge Cases Handled
- Doctor has no availability for specified day → Returns 404 with clear message
- Doctor doesn't offer consultation type → Returns 400 with error
- Date is in the past → Returns 400 with error
- All slots are booked → Returns slots with `is_available: false`
- Invalid date format → Returns 400 with error
- Doctor doesn't exist → Returns 404 with error
- Overlapping appointments → Validation error on creation
- Appointment outside doctor's hours → Validation error

## Files Modified/Created

### Modified:
1. `appointments/models.py` - Added Appointment model
2. `appointments/serializers.py` - Added 4 new serializers
3. `appointments/views.py` - Added AppointmentViewSet with available-slots action
4. `appointments/urls.py` - Registered AppointmentViewSet

### Created:
1. `appointments/utils.py` - Utility functions for slot calculation
2. `appointments/api_tests_appointments_slots.http` - API test file
3. `appointments/migrations/0002_appointment.py` - Migration for Appointment model
4. `APPOINTMENT_SLOTS_IMPLEMENTATION.md` - This documentation

## Next Steps

To use the system:

1. **Create test data:**
   - Register doctors and patients
   - Set up doctor availability schedules
   - Enable consultation types on doctor profiles

2. **Test the endpoints:**
   - Use the provided HTTP test file
   - Follow the workflow example above

3. **Integration:**
   - Frontend can now call the available-slots endpoint
   - Display available/unavailable slots to users
   - Allow booking of available slots
   - Show appointment history

## Support

For questions or issues:
- Check the HTTP test file for example usage
- Review the docstrings in the code
- Test with Django shell for debugging

---

**Implementation Date:** 2025-10-29
**Status:** ✅ Complete and Tested
