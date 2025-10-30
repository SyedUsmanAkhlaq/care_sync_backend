
from django.urls import path
from .views import (
      RegisterView,
      LoginView,
      PatientProfileView,
      DoctorProfileView,
      RequestPasswordResetView,
      ResetPasswordView,
  )

urlpatterns = [
      # Authentication endpoints
      path('register/', RegisterView.as_view(), name='register'),  # Unified registration
      path('login/', LoginView.as_view(), name='login'),

      # Profile endpoints (require authentication)
      path('patient/profile/', PatientProfileView.as_view(), name='patient-profile'),
      path('doctor/profile/', DoctorProfileView.as_view(), name='doctor-profile'),

      # Password Endpoints
      path('password-reset/request/',RequestPasswordResetView.as_view(), name='request-password-reset'),
      path('password-reset/confirm/',ResetPasswordView.as_view(), name='request-password-confirm')
  ]