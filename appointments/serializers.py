from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from .models import DoctorAvailability, Appointment
from users.models import Doctor


class DoctorAvailabilitySerializer(serializers.ModelSerializer):
    """
    Serializer for DoctorAvailability model.
    Handles creating and updating doctor's weekly schedule.
    """

    # Read-only fields for display
    doctor_name = serializers.CharField(
        source='doctor.user.get_full_name',
        read_only=True
    )
    day_name = serializers.CharField(
        source='get_day_of_week_display',
        read_only=True
    )
    consultation_type_display = serializers.CharField(
        source='get_consultation_type_display',
        read_only=True
    )

    class Meta:
        model = DoctorAvailability
        fields = [
            'id',
            'doctor',
            'doctor_name',
            'day_of_week',
            'day_name',
            'start_time',
            'end_time',
            'slot_duration',
            'consultation_type',
            'consultation_type_display',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'doctor']

    def validate(self, data):
        """
        Custom validation at serializer level.
        """
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            if not self.instance:  # Creating new
                if request.user.role == 'doctor':
                    data['doctor'] = request.user.doctor_profile

        return data

    def create(self, validated_data):
        """
        Override create to catch Django ValidationError and convert to DRF ValidationError.
        """
        try:
            return super().create(validated_data)
        except DjangoValidationError as e:
            # Convert Django ValidationError to DRF ValidationError
            raise serializers.ValidationError(e.message_dict)

    def update(self, instance, validated_data):
        """
        Override update to catch Django ValidationError and convert to DRF ValidationError.
        """
        try:
            return super().update(instance, validated_data)
        except DjangoValidationError as e:
            # Convert Django ValidationError to DRF ValidationError
            raise serializers.ValidationError(e.message_dict)


class AvailableSlotSerializer(serializers.Serializer):
    """
    Serializer for individual time slot with availability status.
    """
    start_time = serializers.TimeField(format='%H:%M:%S')
    end_time = serializers.TimeField(format='%H:%M:%S')
    is_available = serializers.BooleanField()


class DoctorInfoSerializer(serializers.ModelSerializer):
    """
    Simplified doctor information for slot availability response.
    """
    id = serializers.IntegerField(source='pk')
    name = serializers.CharField(source='user.get_full_name')
    specialization = serializers.CharField()

    class Meta:
        model = Doctor
        fields = ['id', 'name', 'specialization']


class AvailableSlotsResponseSerializer(serializers.Serializer):
    """
    Complete response serializer for available slots endpoint.
    Returns doctor info, date, consultation type, and list of slots.
    """
    doctor = DoctorInfoSerializer()
    date = serializers.DateField(format='%Y-%m-%d')
    consultation_type = serializers.ChoiceField(choices=['online', 'in_person'])
    slots = AvailableSlotSerializer(many=True)


class AppointmentSerializer(serializers.ModelSerializer):
    """
    Serializer for Appointment model.
    Handles creating and updating appointments.
    """

    # Read-only fields for display
    doctor_name = serializers.CharField(
        source='doctor.user.get_full_name',
        read_only=True
    )
    patient_name = serializers.CharField(
        source='patient.user.get_full_name',
        read_only=True
    )
    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )
    consultation_type_display = serializers.CharField(
        source='get_consultation_type_display',
        read_only=True
    )

    class Meta:
        model = Appointment
        fields = [
            'id',
            'doctor',
            'doctor_name',
            'patient',
            'patient_name',
            'date',
            'start_time',
            'end_time',
            'consultation_type',
            'consultation_type_display',
            'status',
            'status_display',
            'reason',
            'notes',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, data):
        """
        Custom validation at serializer level.
        """
        request = self.context.get('request')

        # Auto-populate patient from request user if patient is booking
        if request and hasattr(request, 'user'):
            if not self.instance:  # Creating new
                if request.user.role == 'patient':
                    data['patient'] = request.user.patient_profile

        return data

    def create(self, validated_data):
        """
        Override create to catch Django ValidationError and convert to DRF ValidationError.
        """
        try:
            return super().create(validated_data)
        except DjangoValidationError as e:
            # Convert Django ValidationError to DRF ValidationError
            raise serializers.ValidationError(e.message_dict)

    def update(self, instance, validated_data):
        """
        Override update to catch Django ValidationError and convert to DRF ValidationError.
        """
        try:
            return super().update(instance, validated_data)
        except DjangoValidationError as e:
            # Convert Django ValidationError to DRF ValidationError
            raise serializers.ValidationError(e.message_dict)