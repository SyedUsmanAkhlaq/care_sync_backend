from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed, NotFound
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import User, Patient, Doctor, PasswordReset

class UserRegistrationSerializer(serializers.Serializer):
    """Unified registration for both patients and doctors - only basic information"""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    password_confirm = serializers.CharField(write_only=True, style={'input_type': 'password'})
    first_name = serializers.CharField(max_length=50)
    last_name = serializers.CharField(max_length=50)
    phone = serializers.CharField(max_length=15)
    role = serializers.ChoiceField(choices=['patient', 'doctor'])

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
                "password_confirm": "Passwords don't match"
            })
        return data

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")
        role = validated_data.get("role")

        # Create user
        user = User.objects.create_user(
            password=password,
            **validated_data
        )

        # Create role-specific profile with empty optional fields
        if role == "patient":
            Patient.objects.create(user=user)
        elif role == "doctor":
            # Create doctor profile - unverified and with empty professional fields
            # These will be filled later via profile update
            Doctor.objects.create(
                user=user,
                specialization="",  # To be filled later
                license_number=None,  # To be filled later
                years_of_experience=0,  # To be filled later
                qualification="",  # To be filled later
                consultation_fee=None,  # To be filled later
                is_verified=False
            )

        return user


# Keep old serializer for backward compatibility if needed
class PatientRegistrationSerializer(serializers.Serializer):

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    password_confirm = serializers.CharField(write_only=True, style={'input_type': 'password'})
    first_name = serializers.CharField(max_length=50)
    last_name = serializers.CharField(max_length=50)
    phone = serializers.CharField(max_length=15)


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
            raise AuthenticationFailed("Invalid email or password")

        if not user.is_active:
            raise AuthenticationFailed("Account is deactivated")

        if user.role == 'doctor':
            try:
                if not user.doctor_profile.is_verified:
                    raise AuthenticationFailed("Your account is pending verification. Please wait for admin approval.")
            except Doctor.DoesNotExist:
                raise NotFound("Doctor profile not found")

        data['user'] = user
        return data
            

class UserSerializer(serializers.ModelSerializer):
    """Basic user information serializer"""
    
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'role', 'first_name', 'last_name', 'full_name',
            'phone', 'profile_picture', 'date_joined'
        ]
        read_only_fields = ['id', 'email', 'role', 'date_joined']


class PatientProfileSerializer(serializers.ModelSerializer):
    """Complete patient profile with all fields"""

    user = UserSerializer(read_only=True)
    age = serializers.IntegerField(source='get_age', read_only=True)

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
            'emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relationship'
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


class DoctorProfileUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating doctor profile - includes user fields"""

    # User fields that can be updated
    first_name = serializers.CharField(max_length=50, required=False)
    last_name = serializers.CharField(max_length=50, required=False)
    phone = serializers.CharField(max_length=15, required=False)
    profile_picture = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = Doctor
        fields = [
            # User fields
            'first_name', 'last_name', 'phone', 'profile_picture',
            # Doctor professional fields
            'specialization', 'license_number', 'years_of_experience',
            'qualification', 'bio',
            'consultation_fee', 'online_consultation_fee',
            'is_available_online', 'is_available_inperson'
        ]
        # All fields are optional for partial updates
        extra_kwargs = {
            'specialization': {'required': False},
            'license_number': {'required': False},
            'years_of_experience': {'required': False},
            'qualification': {'required': False},
            'consultation_fee': {'required': False},
        }

    def validate_license_number(self, value):
        """Check if license number already exists (excluding current doctor)"""
        if value:
            existing = Doctor.objects.filter(license_number=value).exclude(id=self.instance.id)
            if existing.exists():
                raise serializers.ValidationError("License number already registered")
        return value

    def update(self, instance, validated_data):
        """Update both User and Doctor models"""

        # Extract user fields
        user_fields = ['first_name', 'last_name', 'phone', 'profile_picture']
        user_data = {k: validated_data.pop(k) for k in user_fields if k in validated_data}

        # Update user fields
        user = instance.user
        for key, value in user_data.items():
            setattr(user, key, value)
        user.save()

        # Update doctor fields
        for key, value in validated_data.items():
            setattr(instance, key, value)
        instance.save()

        return instance


class RequestPasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        """Normalize email - validation happens in save()"""
        return value.lower()

    def save(self):
        """Generate and send OTP"""
        email = self.validated_data['email']

        # Try to get user
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            # Security: Don't reveal email doesn't exist
            # Just return None silently - view will return success anyway
            return None
        
        # Invalidate old OTPs
        user.password_resets.filter(is_used=False).update(is_used=True)

        # Generate new OTP
        from .utils import generate_otp
        otp = generate_otp()
        
        # Save OTP to database
        PasswordReset.objects.create(user=user, otp=otp)
        
        # Send email (best effort - don't fail if email fails)
        from .utils import send_otp_email
        email_sent = send_otp_email(email, otp)
        
        if not email_sent:
            # Log for debugging but don't tell user
            print(f"Warning: Failed to send OTP to {email}")
        
        return user


class ResetPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=4)
    new_password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    password_confirm = serializers.CharField(write_only=True, style={'input_type': 'password'})

    def validate(self, data):
        """Validate password reset request"""
        
        # Check passwords match
        if data['new_password'] != data['password_confirm']:
            raise serializers.ValidationError({
                'password_confirm': "Passwords don't match"
            })

        # Get user
        email = data['email']
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            # Security: Same message as invalid OTP
            raise serializers.ValidationError("Invalid email or OTP")
        
        # Get OTP record
        otp = data['otp']
        try:
            otp_record = PasswordReset.objects.get(
                user=user,
                otp=otp,
                is_used=False
            )
        except PasswordReset.DoesNotExist:
            raise serializers.ValidationError("Invalid or expired OTP")

        # Check if expired
        if otp_record.is_expired():
            # Mark as used to prevent reuse
            otp_record.is_used = True
            otp_record.save()
            raise serializers.ValidationError("Invalid or expired OTP")
            
        # Validate password strength
        from django.contrib.auth.password_validation import validate_password
        validate_password(data['new_password'])

        # Store for save() method
        data['user'] = user
        data['otp_record'] = otp_record

        return data

    def save(self):
        """Update password and mark OTP as used"""
        user = self.validated_data['user']
        otp_record = self.validated_data['otp_record']
        new_password = self.validated_data['new_password']
        
        # Update password (set_password hashes it)
        user.set_password(new_password)
        user.save()
        
        # Mark OTP as used
        otp_record.is_used = True
        otp_record.save()
        
        return user