from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DoctorAvailabilityViewSet, AppointmentViewSet

# Create a router
router = DefaultRouter()

# Register the viewsets
router.register(r'availability', DoctorAvailabilityViewSet, basename='availability')
router.register(r'appointments', AppointmentViewSet, basename='appointment')

urlpatterns = [
    # Include all routes from router
    path('', include(router.urls)),
]