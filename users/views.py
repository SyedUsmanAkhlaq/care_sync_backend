from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.exceptions import PermissionDenied, NotFound
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.authentication import JWTAuthentication
from .serializers import (
    UserRegistrationSerializer,
    PatientRegistrationSerializer,
    DoctorRegistrationSerializer,
    LoginSerializer,
    PatientProfileUpdateSerializer,
    DoctorProfileUpdateSerializer,
    PatientProfileSerializer,
    DoctorSerializer,
    RequestPasswordResetSerializer,
    ResetPasswordSerializer
)
from .models import Patient, Doctor


class RegisterView(APIView):
    """
    POST /api/auth/register
    Unified registration endpoint for both patients and doctors
    """

    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)  # This will raise ValidationError automatically
        user = serializer.save()

        # Generate tokens
        refresh = RefreshToken.for_user(user)
        access = refresh.access_token

        # Build response
        response_data = {
            'message': f'{user.role.capitalize()} registered successfully',
            'user': {
                'id': str(user.id),
                'email': user.email,
                'role': user.role,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'phone': user.phone,
                'is_active': user.is_active,
                'date_joined': user.date_joined,
                'last_login': user.last_login,
                'profile_picture': user.profile_picture.url if user.profile_picture else None,
            },
            'tokens': {
                'refresh': str(refresh),
                'access': str(access),
            },
        }

        # Add role-specific profile info if needed
        if user.role == 'patient':
            response_data['profile_completed'] = False
            response_data['next_step'] = 'Complete your medical profile'
        elif user.role == 'doctor':
            response_data['profile_completed'] = False
            response_data['next_step'] = 'Complete your professional profile'
            response_data['note'] = 'Your account will be verified by admin after profile completion'

        return Response(response_data, status=status.HTTP_201_CREATED)


class PatientRegistrationView(APIView):

    """
    POST /api/auth/register/patient
    Register a new patient user
    """
    
    def post(self, request):

        # Create the serializer with request data.
        serializer = PatientRegistrationSerializer(data=request.data)

        # Validate the serializer.
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        # Create the user and patient profile.
        user = serializer.save()

        # Generate the tokens.
        refresh = RefreshToken.for_user(user)
        access = refresh.access_token

        # Return the response.
        return Response(
            {
                'message': 'Patient registered successfully',
                'user': {
                    'id': str(user.id),
                    'email': user.email,
                    'role': user.role,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'phone': user.phone,
                    'is_active': user.is_active,
                    'date_joined': user.date_joined,
                    'last_login': user.last_login,
                    'profile_picture': user.profile_picture.url if user.profile_picture else None,
                },
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(access),
                },
            },
            status=status.HTTP_201_CREATED
        )


class DoctorRegistrationView(APIView):
    """
    POST /api/auth/register/doctor
    Register a new doctor user
    """
    
    def post(self, request):

        serializer = DoctorRegistrationSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.save()

        refresh = RefreshToken.for_user(user)
        access = refresh.access_token

        return Response(
            {
                'message': 'Doctor registered successfully',
                'user': {
                    'id': str(user.id),
                    'email': user.email,
                    'role': user.role,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'phone': user.phone,
                    'is_active': user.is_active,
                    'date_joined': user.date_joined,
                    'last_login': user.last_login,
                    'profile_picture': user.profile_picture.url if user.profile_picture else None,
                },
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(access),
                },
            },
            status=status.HTTP_201_CREATED
        )


class LoginView(APIView):
    """
    POST /api/auth/login
    Login for all user types (Patient, Doctor, Admin)
    """
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']

        refresh = RefreshToken.for_user(user)
        access = refresh.access_token

        if user.role == 'patient':
            patient = Patient.objects.get(user=user)
            return Response(
                {
                    'message': 'Login successful',
                    'user': {
                        'id': str(user.id),
                        'email': user.email,
                        'role': user.role,
                        'first_name': user.first_name,
                        'last_name': user.last_name,
                        'phone': user.phone,
                        'is_active': user.is_active,
                        'date_joined': user.date_joined,
                        'last_login': user.last_login,
                        'profile_picture': user.profile_picture.url if user.profile_picture else None,
                    },
                    'patient': {
                        'id': str(patient.id),
                        'user': str(patient.user.id),
                        'gender': patient.gender,
                        'date_of_birth': patient.date_of_birth,
                        'blood_group': patient.blood_group,
                        'weight': patient.weight,
                        'height': patient.height,
                        'allergies': patient.allergies,
                        'medical_condition': patient.medical_condition,
                        'emergency_contact_name': patient.emergency_contact_name,
                        'emergency_contact_phone': patient.emergency_contact_phone,
                        'emergency_contact_relationship': patient.emergency_contact_relationship,
                    },
                    'tokens': {
                        'refresh': str(refresh),
                        'access': str(access),
                    },
                },
                status=status.HTTP_200_OK
            )
        elif user.role == 'doctor':
            doctor = Doctor.objects.get(user=user)
            return Response(
                {
                    'message': 'Login successful',
                    'user': {
                        'id': str(user.id),
                        'email': user.email,
                        'role': user.role,
                        'first_name': user.first_name,
                        'last_name': user.last_name,
                        'phone': user.phone,
                        'is_active': user.is_active,
                        'date_joined': user.date_joined,
                        'last_login': user.last_login,
                        'profile_picture': user.profile_picture.url if user.profile_picture else None,
                    },
                    'doctor': {
                        'id': str(doctor.id),
                        'user': str(doctor.user.id),
                        'specialization': doctor.specialization,
                        'license_number': doctor.license_number,
                        'years_of_experience': doctor.years_of_experience,
                        'qualification': doctor.qualification,
                        'consultation_fee': doctor.consultation_fee,
                        'online_consultation_fee': doctor.online_consultation_fee,
                        'bio': doctor.bio,
                        'is_available_online': doctor.is_available_online,
                        'is_available_inperson': doctor.is_available_inperson,
                    },
                    'tokens': {
                        'refresh': str(refresh),
                        'access': str(access),
                    },
                },
                status=status.HTTP_200_OK
            )
        elif user.role == 'admin':
            return Response(
                {
                    'message': 'Login successful',
                    'user': {
                        'id': str(user.id),
                        'email': user.email,
                        'role': user.role,
                        'first_name': user.first_name,
                        'last_name': user.last_name,
                        'phone': user.phone,
                        'is_active': user.is_active,
                        'date_joined': user.date_joined,
                        'last_login': user.last_login,
                        'profile_picture': user.profile_picture.url if user.profile_picture else None,
                    },
                    'tokens': {
                        'refresh': str(refresh),
                        'access': str(access),
                    },
                },
                status=status.HTTP_200_OK
            )

class PatientProfileView(APIView):
    """
    GET /api/patient/profile/ - Retrieve patient profile
    PATCH /api/patient/profile/ - Update patient profile
    Requires JWT authentication
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get current patient's profile"""
        # Verify user is a patient
        if request.user.role != 'patient':
            raise PermissionDenied('Only patients can access this endpoint')

        try:
            patient = Patient.objects.get(user=request.user)
            serializer = PatientProfileSerializer(patient)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Patient.DoesNotExist:
            raise NotFound('Patient profile not found')

    def patch(self, request):
        """Update patient profile (including profile picture)"""
        # Verify user is a patient
        if request.user.role != 'patient':
            raise PermissionDenied('Only patients can access this endpoint')

        try:
            patient = Patient.objects.get(user=request.user)
        except Patient.DoesNotExist:
            raise NotFound('Patient profile not found')

        # Update profile with provided data
        serializer = PatientProfileUpdateSerializer(
            patient,
            data=request.data,
            partial=True  # Allows partial updates
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        # Refresh user data from database
        user = request.user
        user.refresh_from_db()

        # Return updated profile in same format as login
        return Response(
            {
                'message': 'Profile updated successfully',
                'user': {
                    'id': str(user.id),
                    'email': user.email,
                    'role': user.role,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'phone': user.phone,
                    'is_active': user.is_active,
                    'date_joined': user.date_joined,
                    'last_login': user.last_login,
                    'profile_picture': user.profile_picture.url if user.profile_picture else None,
                },
                'patient': {
                    'id': str(patient.id),
                    'user': str(patient.user.id),
                    'gender': patient.gender,
                    'date_of_birth': patient.date_of_birth,
                    'blood_group': patient.blood_group,
                    'weight': patient.weight,
                    'height': patient.height,
                    'allergies': patient.allergies,
                    'medical_condition': patient.medical_condition,
                    'emergency_contact_name': patient.emergency_contact_name,
                    'emergency_contact_phone': patient.emergency_contact_phone,
                    'emergency_contact_relationship': patient.emergency_contact_relationship,
                },
            },
            status=status.HTTP_200_OK
        )


class DoctorProfileView(APIView):
    """
    GET /api/doctor/profile/ - Retrieve doctor profile
    PATCH /api/doctor/profile/ - Update doctor profile
    Requires JWT authentication
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get current doctor's profile"""
        # Verify user is a doctor
        if request.user.role != 'doctor':
            raise PermissionDenied('Only doctors can access this endpoint')

        try:
            doctor = Doctor.objects.get(user=request.user)
            serializer = DoctorSerializer(doctor)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Doctor.DoesNotExist:
            raise NotFound('Doctor profile not found')

    def patch(self, request):
        """Update doctor profile (including profile picture)"""
        # Verify user is a doctor
        if request.user.role != 'doctor':
            raise PermissionDenied('Only doctors can access this endpoint')

        try:
            doctor = Doctor.objects.get(user=request.user)
        except Doctor.DoesNotExist:
            raise NotFound('Doctor profile not found')

        # Update profile with provided data
        serializer = DoctorProfileUpdateSerializer(
            doctor,
            data=request.data,
            partial=True  # Allows partial updates
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        # Refresh user data from database
        user = request.user
        user.refresh_from_db()

        # Return updated profile in same format as login
        return Response(
            {
                'message': 'Profile updated successfully',
                'user': {
                    'id': str(user.id),
                    'email': user.email,
                    'role': user.role,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'phone': user.phone,
                    'is_active': user.is_active,
                    'date_joined': user.date_joined,
                    'last_login': user.last_login,
                    'profile_picture': user.profile_picture.url if user.profile_picture else None,
                },
                'doctor': {
                    'id': str(doctor.id),
                    'user': str(doctor.user.id),
                    'specialization': doctor.specialization,
                    'license_number': doctor.license_number,
                    'years_of_experience': doctor.years_of_experience,
                    'qualification': doctor.qualification,
                    'consultation_fee': doctor.consultation_fee,
                    'online_consultation_fee': doctor.online_consultation_fee,
                    'bio': doctor.bio,
                    'is_available_online': doctor.is_available_online,
                    'is_available_inperson': doctor.is_available_inperson,
                },
            },
            status=status.HTTP_200_OK
        )


class RequestPasswordResetView(APIView):
    """
    POST /api/request-password-reset/ - Request password reset
    """

    permission_classes = [AllowAny]

    def post(self, request):
        """Send password reset email"""

        serializer = RequestPasswordResetSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'If your email is registered, you will receive a password reset code'
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        

class ResetPasswordView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()

            return Response({
                'message': 'Password reset successfully, Please login with your new password.'
            },status=status.HTTP_200_OK)

        errors = serializer.errors

        if 'non_fields_errors' in errors:
            error_message = errors['non_fields_error'][0]
        else:
            first_field = next(iter(errors))
            error_message = errors[first_field][0]
        
        return Response({
            'message': error_message,
        },status=status.HTTP_400_BAD_REQUEST)

