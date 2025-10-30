from datetime import datetime
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import DoctorAvailability, Appointment
from .serializers import (
    DoctorAvailabilitySerializer,
    AppointmentSerializer,
    AvailableSlotsResponseSerializer
)
from .utils import get_available_slots, validate_appointment_date
from users.models import Doctor

class DoctorAvailabilityViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing doctor availability.
    
    Provides endpoints:
    - GET /availability/          - List all availabilities for logged-in doctor
    - POST /availability/         - Create new availability
    - GET /availability/{id}/     - Get specific availability
    - PATCH /availability/{id}/   - Update availability
    - DELETE /availability/{id}/  - Delete availability
    """
    
    serializer_class = DoctorAvailabilitySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        Return availabilities only for the logged-in doctor.
        Doctors can only see/manage their own schedules.
        """
        user = self.request.user
        
        # Only doctors can access this endpoint
        if user.role != 'doctor':
            return DoctorAvailability.objects.none()
        
        # Return only this doctor's availabilities
        return DoctorAvailability.objects.filter(
            doctor=user.doctor_profile
        ).order_by('day_of_week', 'start_time')
    
    def get_serializer_context(self):
        """
        Pass request context to serializer.
        This allows serializer to access request.user
        """
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    def create(self, request, *args, **kwargs):
        """
        Create new availability.
        Override to add custom response message.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        return Response({
            'message': 'Availability created successfully',
            'data': serializer.data
        }, status=status.HTTP_201_CREATED)
    
    def update(self, request, *args, **kwargs):
        """
        Update availability.
        Override to add custom response message.
        """
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        return Response({
            'message': 'Availability updated successfully',
            'data': serializer.data
        })
    
    def destroy(self, request, *args, **kwargs):
        """
        Delete availability.
        Override to add custom response message.
        """
        instance = self.get_object()
        self.perform_destroy(instance)

        return Response({
            'message': 'Availability deleted successfully'
        }, status=status.HTTP_200_OK)


class AppointmentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing appointments.

    Provides endpoints:
    - GET /appointments/                    - List appointments
    - POST /appointments/                   - Create new appointment
    - GET /appointments/{id}/               - Get specific appointment
    - PATCH /appointments/{id}/             - Update appointment
    - DELETE /appointments/{id}/            - Delete appointment
    - GET /appointments/available-slots/    - Get available time slots
    """

    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """
        Return appointments based on user role.
        - Patients see their own appointments
        - Doctors see appointments with them
        - Admins see all appointments
        """
        user = self.request.user

        if user.role == 'patient':
            return Appointment.objects.filter(
                patient=user.patient_profile
            ).select_related('doctor__user', 'patient__user')

        elif user.role == 'doctor':
            return Appointment.objects.filter(
                doctor=user.doctor_profile
            ).select_related('doctor__user', 'patient__user')

        elif user.role == 'admin':
            return Appointment.objects.all().select_related(
                'doctor__user', 'patient__user'
            )

        return Appointment.objects.none()

    def get_serializer_context(self):
        """
        Pass request context to serializer.
        """
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    @action(detail=False, methods=['get'], url_path='available-slots')
    def available_slots(self, request):
        """
        Get available time slots for a doctor on a specific date.

        Query Parameters:
            - doctor_id (required): ID of the doctor
            - date (required): Date in YYYY-MM-DD format
            - consultation_type (required): 'online' or 'in_person'

        Returns:
            JSON response with doctor info and list of available/unavailable slots

        Example:
            GET /api/appointments/available-slots/?doctor_id=1&date=2025-11-04&consultation_type=online

        Response:
            {
                "doctor": {
                    "id": 1,
                    "name": "Dr. Jane Smith",
                    "specialization": "Cardiology"
                },
                "date": "2025-11-04",
                "consultation_type": "online",
                "slots": [
                    {"start_time": "09:00:00", "end_time": "09:30:00", "is_available": true},
                    {"start_time": "09:30:00", "end_time": "10:00:00", "is_available": false}
                ]
            }
        """

        # Get query parameters
        doctor_id = request.query_params.get('doctor_id')
        date_str = request.query_params.get('date')
        consultation_type = request.query_params.get('consultation_type')

        # Validate required parameters
        if not doctor_id:
            return Response(
                {
                    'status_code': status.HTTP_400_BAD_REQUEST,
                    'success': False,
                    'data': None,
                    'message': 'doctor_id is required'
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if not date_str:
            return Response(
                {
                    'status_code': status.HTTP_400_BAD_REQUEST,
                    'success': False,
                    'data': None,
                    'message': 'date is required (format: YYYY-MM-DD)'
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if not consultation_type:
            return Response(
                {
                    'status_code': status.HTTP_400_BAD_REQUEST,
                    'success': False,
                    'data': None,
                    'message': 'consultation_type is required (online or in_person)'
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate consultation_type
        if consultation_type not in ['online', 'in_person']:
            return Response(
                {
                    'status_code': status.HTTP_400_BAD_REQUEST,
                    'success': False,
                    'data': None,
                    'message': 'consultation_type must be either "online" or "in_person"'
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate and parse date
        try:
            appointment_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {
                    'status_code': status.HTTP_400_BAD_REQUEST,
                    'success': False,
                    'data': None,
                    'message': 'Invalid date format. Use YYYY-MM-DD'
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check if date is in the past
        is_valid, error_message = validate_appointment_date(appointment_date)
        if not is_valid:
            return Response(
                {
                    'status_code': status.HTTP_400_BAD_REQUEST,
                    'success': False,
                    'data': None,
                    'message': error_message
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Get doctor
        try:
            doctor = Doctor.objects.select_related('user').get(pk=doctor_id)
        except Doctor.DoesNotExist:
            return Response(
                {
                    'status_code': status.HTTP_404_NOT_FOUND,
                    'success': False,
                    'data': None,
                    'message': f'Doctor with id {doctor_id} not found'
                },
                status=status.HTTP_404_NOT_FOUND
            )

        # Check if doctor offers this consultation type
        if consultation_type == 'online' and not doctor.is_available_online:
            return Response(
                {
                    'status_code': status.HTTP_400_BAD_REQUEST,
                    'success': False,
                    'data': None,
                    'message': 'Doctor does not offer online consultations'
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if consultation_type == 'in_person' and not doctor.is_available_inperson:
            return Response(
                {
                    'status_code': status.HTTP_400_BAD_REQUEST,
                    'success': False,
                    'data': None,
                    'message': 'Doctor does not offer in-person consultations'
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Get available slots
        slots = get_available_slots(doctor, appointment_date, consultation_type)

        # Check if doctor has any availability for this day
        if not slots:
            day_name = appointment_date.strftime('%A')
            return Response(
                {
                    'status_code': status.HTTP_404_NOT_FOUND,
                    'success': False,
                    'data': None,
                    'message': f'Doctor has no {consultation_type} availability on {day_name}s'
                },
                status=status.HTTP_404_NOT_FOUND
            )

        # Prepare response data
        response_data = {
            'doctor': doctor,
            'date': appointment_date,
            'consultation_type': consultation_type,
            'slots': slots
        }

        # Serialize response
        serializer = AvailableSlotsResponseSerializer(response_data)

        return Response(
            {
                'status_code': status.HTTP_200_OK,
                'success': True,
                'data': serializer.data,
                'message': 'Available slots retrieved successfully'
            },
            status=status.HTTP_200_OK
        )