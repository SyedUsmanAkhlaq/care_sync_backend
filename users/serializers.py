from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import User, Patient, Doctor

class PatientRegistrationSerializer(serializers.Serializer):

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    password_confirm = serializers.CharField(write_only=True, style={'input_type': 'password'})
    first_name = serializers.CharField(max_length=50)
    last_name = serializers.CharField(max_length=50)

    phone = serializers.CharField(max_length=15, required=False, allow_blank=True)


    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered")
        return value.lower()

    def validate_password(self, value):
        validate_password(value)
        return value

    def validate(self, data):
        if data.get("password") != data.get("password_confirm"):
            raise serializers.ValidationError({
                "password_confirm": "Password don't match"
            })
        return data

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")
        user = User.objects.create_user(
            password=password,
            role="patient",
            **validated_data
        )

        # Create patient profile with empty optional fields
        Patient.objects.create(user=user)

        return user



class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    

    def validate(self, data):
        email = data.get("email", "").lower()
        password = data.get("password")

        if not email or not password:
            raise serializers.ValidationError("Email and password are required")

        user = authenticate(username=email, password=password)

        if not user:
            raise serializers.ValidationError("Invalid email or password")

        if not user.is_active:
            raise serializers.ValidationError("Account is deactivated")

        if user.role == 'doctor':
            try:
                if not user.doctor_profile.is_verified:
                    raise serializers.ValidationError("Your account is pending verification. Please wait for admin approval.")
            except Doctor.DoesNotExist:
                raise serializers.ValidationError("Doctor profile not found")
        
        data['user'] = user
        return data
            

class UserSerializer(serializers.ModelSerializer):
    """Basic user information serializer"""
    
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'role', 'first_name', 'last_name', 'full_name',
            'phone', 'profile_picture', 'is_verified', 'date_joined'
        ]
        read_only_fields = ['id', 'email', 'role', 'is_verified', 'date_joined']


class PatientProfileSerializer(serializers.ModelSerializer):
    """Complete patient profile with all fields"""

    user = UserSerializer(read_only=True)
    age = serializers.IntegerField(source='get_age', read_only=True)
    full_address = serializers.CharField(read_only=True)
    
    class Meta:
        model = Patient
        fields = '__all__'
        read_only_fields = ['user', 'created_at', 'updated_at']
    
    def validate_date_of_birth(self, value):
        """Ensure patient is not from future"""
        from datetime import date
        if value > date.today():
            raise serializers.ValidationError("Date of birth cannot be in the future")
        
        # Optional: Check minimum age (e.g., must be at least 1 year old)
        age = date.today().year - value.year
        if age < 0:
            raise serializers.ValidationError("Invalid date of birth")
        
        return value


class PatientProfileUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating patient profile - includes user fields"""
    
    # User fields that can be updated
    first_name = serializers.CharField(max_length=50, required=False)
    last_name = serializers.CharField(max_length=50, required=False)
    phone = serializers.CharField(max_length=15, required=False, allow_blank=True)
    profile_picture = serializers.ImageField(required=False, allow_null=True)
    
    class Meta:
        model = Patient
        fields = [
            # User fields
            'first_name', 'last_name', 'phone', 'profile_picture',
            # Patient fields
            'gender', 'date_of_birth', 'blood_group', 'weight', 'height',
            'allergies', 'medical_condition',
            'emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relationship',
            'address_line_1', 'address_line_2', 'city', 'state', 'zip_code', 'country'
        ]
    
    def update(self, instance, validated_data):
        """Update both User and Patient models"""
        
        # Extract user fields
        user_fields = ['first_name', 'last_name', 'phone', 'profile_picture']
        user_data = {k: validated_data.pop(k) for k in user_fields if k in validated_data}
        
        # Update user fields
        user = instance.user
        for key, value in user_data.items():
            setattr(user, key, value)
        user.save()
        
        # Update patient fields
        for key, value in validated_data.items():
            setattr(instance, key, value)
        instance.save()
        
        return instance


class DoctorRegistrationSerializer(serializers.Serializer):
    """Doctor registration - requires professional details"""
    
    # User fields (required)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    password_confirm = serializers.CharField(write_only=True, style={'input_type': 'password'})
    first_name = serializers.CharField(max_length=50)
    last_name = serializers.CharField(max_length=50)
    phone = serializers.CharField(max_length=15)
    
    # Doctor professional fields (required)
    specialization = serializers.CharField(max_length=100)
    license_number = serializers.CharField(max_length=50)
    years_of_experience = serializers.IntegerField(min_value=0)
    qualification = serializers.CharField(max_length=200)
    
    # Consultation fees (required)
    consultation_fee = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0)
    online_consultation_fee = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=0, required=False, allow_null=True
    )
    
    # Optional fields
    bio = serializers.CharField(required=False, allow_blank=True)
    is_available_online = serializers.BooleanField(default=False)
    is_available_inperson = serializers.BooleanField(default=True)
    
    def validate_email(self, value):
        """Check if email already exists"""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered")
        return value.lower()
    
    def validate_license_number(self, value):
        """Check if license number already exists"""
        if Doctor.objects.filter(license_number=value).exists():
            raise serializers.ValidationError("License number already registered")
        return value
    
    def validate_password(self, value):
        """Validate password using Django's password validators"""
        validate_password(value)
        return value
    
    def validate(self, data):
        """Check if passwords match"""
        if data.get('password') != data.get('password_confirm'):
            raise serializers.ValidationError({
                'password_confirm': "Passwords don't match"
            })
        return data
    
    def create(self, validated_data):
        """Create user and doctor profile"""
        # Remove password_confirm
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        
        # Separate doctor-specific fields
        doctor_fields = [
            'specialization', 'license_number', 'years_of_experience', 
            'qualification', 'consultation_fee', 'online_consultation_fee',
            'bio', 'is_available_online', 'is_available_inperson'
        ]
        doctor_data = {k: validated_data.pop(k) for k in doctor_fields if k in validated_data}
        
        # Create user with role='doctor'
        user = User.objects.create_user(
            password=password,
            role='doctor',
            **validated_data
        )
        
        # Create doctor profile (unverified by default)
        Doctor.objects.create(
            user=user,
            is_verified=False,  # Will be verified by admin
            **doctor_data
        )
        
        return user


class DoctorSerializer(serializers.ModelSerializer):
    """Doctor profile serializer for public viewing"""
    
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Doctor
        fields = [
            'id', 'user', 'specialization', 'license_number',
            'years_of_experience', 'qualification', 'bio',
            'consultation_fee', 'online_consultation_fee',
            'is_available_online', 'is_available_inperson',
            'is_verified', 'created_at'
        ]
        read_only_fields = ['id', 'is_verified', 'created_at']


class DoctorListSerializer(serializers.ModelSerializer):
    """Simplified doctor serializer for listing - excludes sensitive info"""
    
    doctor_name = serializers.CharField(source='user.get_full_name', read_only=True)
    profile_picture = serializers.ImageField(source='user.profile_picture', read_only=True)
    
    class Meta:
        model = Doctor
        fields = [
            'id', 'doctor_name', 'profile_picture', 'specialization',
            'years_of_experience', 'consultation_fee', 'online_consultation_fee',
            'is_available_online', 'is_available_inperson'
        ]