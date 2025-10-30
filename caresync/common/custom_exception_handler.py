
from rest_framework.views import exception_handler

def custom_exception_handler(exc, context):

    response = exception_handler(exc, context)

    if response is not None:
        # Handle different error response formats
        if isinstance(response.data, dict):
            # Check if it's a simple error with 'detail' key
            if 'detail' in response.data:
                message = response.data['detail']
            else:
                # It's a validation error with field-specific errors
                # Format: {'field_name': ['error message'], ...}
                message = response.data
        else:
            # Handle list or other formats
            message = response.data

        custom_data = {
            'status_code': response.status_code,
            'success': False,
            'data': None,
            'message': message
        }

        response.data = custom_data

    return response