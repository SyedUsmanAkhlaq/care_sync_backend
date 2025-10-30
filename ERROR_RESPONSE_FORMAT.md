# API Error Response Format

All API errors follow a standardized format for consistent client-side handling.

## Error Response Structure

```json
{
  "statusCode": 400,
  "errorCode": "VALIDATION_ERROR",
  "message": "Human-readable error message",
  "details": [
    {
      "field": "email",
      "reason": "This field is required"
    }
  ],
  "timestamp": "2025-10-24T10:00:00Z",
  "path": "/api/auth/register/"
}
```

## Fields Description

| Field | Description | Example | Required |
|-------|-------------|---------|----------|
| `statusCode` | HTTP status code | 400 | Yes |
| `errorCode` | Application-specific error code | `VALIDATION_ERROR` | Yes |
| `message` | Human-readable error message | "Validation failed" | Yes |
| `details` | Array of specific field errors | See below | No |
| `timestamp` | ISO 8601 timestamp | "2025-10-24T10:00:00Z" | Yes |
| `path` | API endpoint path | "/api/auth/register/" | Yes |

## Error Codes Reference

### Validation Errors (1xxx)
- `VALIDATION_ERROR` - General validation error
- `INVALID_EMAIL` - Email format is invalid
- `INVALID_PASSWORD` - Password doesn't meet requirements
- `PASSWORD_MISMATCH` - Password and confirmation don't match
- `REQUIRED_FIELD_MISSING` - Required field not provided
- `INVALID_FIELD_FORMAT` - Field format is incorrect

### Authentication Errors (2xxx)
- `AUTHENTICATION_FAILED` - General authentication failure
- `INVALID_CREDENTIALS` - Invalid email or password
- `TOKEN_EXPIRED` - Authentication token has expired
- `TOKEN_INVALID` - Authentication token is invalid
- `NOT_AUTHENTICATED` - User is not authenticated
- `ACCOUNT_DEACTIVATED` - Account has been deactivated
- `ACCOUNT_NOT_VERIFIED` - Doctor account pending admin verification

### Authorization Errors (3xxx)
- `PERMISSION_DENIED` - User doesn't have permission
- `INSUFFICIENT_PERMISSIONS` - Insufficient permissions for this action

### Resource Errors (4xxx)
- `NOT_FOUND` - Resource not found
- `RESOURCE_NOT_FOUND` - Specific resource not found
- `USER_NOT_FOUND` - User not found
- `PROFILE_NOT_FOUND` - User profile not found

### Duplicate/Conflict Errors (5xxx)
- `DUPLICATE_ENTRY` - Duplicate entry
- `EMAIL_ALREADY_EXISTS` - Email already registered
- `LICENSE_ALREADY_EXISTS` - License number already registered

### Server Errors (6xxx)
- `INTERNAL_SERVER_ERROR` - Internal server error
- `DATABASE_ERROR` - Database operation failed

### Rate Limiting (7xxx)
- `RATE_LIMIT_EXCEEDED` - Too many requests

### Method Errors (8xxx)
- `METHOD_NOT_ALLOWED` - HTTP method not allowed

## Error Response Examples

### 1. Validation Error - Missing Required Fields

**Request:**
```http
POST /api/auth/register/
Content-Type: application/json

{
  "email": "user@example.com"
}
```

**Response:** `400 Bad Request`
```json
{
  "statusCode": 400,
  "errorCode": "VALIDATION_ERROR",
  "message": "Validation failed",
  "details": [
    {
      "field": "password",
      "reason": "This field is required."
    },
    {
      "field": "first_name",
      "reason": "This field is required."
    },
    {
      "field": "last_name",
      "reason": "This field is required."
    },
    {
      "field": "phone",
      "reason": "This field is required."
    },
    {
      "field": "role",
      "reason": "This field is required."
    }
  ],
  "timestamp": "2025-10-24T10:00:00Z",
  "path": "/api/auth/register/"
}
```

### 2. Duplicate Email Error

**Request:**
```http
POST /api/auth/register/
Content-Type: application/json

{
  "email": "existing@example.com",
  "password": "SecurePass123!",
  "password_confirm": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+1234567890",
  "role": "patient"
}
```

**Response:** `400 Bad Request`
```json
{
  "statusCode": 400,
  "errorCode": "EMAIL_ALREADY_EXISTS",
  "message": "Validation failed",
  "details": [
    {
      "field": "email",
      "reason": "Email already registered"
    }
  ],
  "timestamp": "2025-10-24T10:00:00Z",
  "path": "/api/auth/register/"
}
```

### 3. Password Mismatch Error

**Request:**
```http
POST /api/auth/register/
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePass123!",
  "password_confirm": "DifferentPass123!",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+1234567890",
  "role": "patient"
}
```

**Response:** `400 Bad Request`
```json
{
  "statusCode": 400,
  "errorCode": "PASSWORD_MISMATCH",
  "message": "Validation failed",
  "details": [
    {
      "field": "password_confirm",
      "reason": "Passwords don't match"
    }
  ],
  "timestamp": "2025-10-24T10:00:00Z",
  "path": "/api/auth/register/"
}
```

### 4. Authentication Failed - Invalid Credentials

**Request:**
```http
POST /api/auth/login/
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "wrongpassword"
}
```

**Response:** `401 Unauthorized`
```json
{
  "statusCode": 401,
  "errorCode": "INVALID_CREDENTIALS",
  "message": "Invalid email or password",
  "timestamp": "2025-10-24T10:00:00Z",
  "path": "/api/auth/login/"
}
```

### 5. Account Not Verified (Doctor)

**Request:**
```http
POST /api/auth/login/
Content-Type: application/json

{
  "email": "doctor@example.com",
  "password": "correctpassword"
}
```

**Response:** `401 Unauthorized`
```json
{
  "statusCode": 401,
  "errorCode": "ACCOUNT_NOT_VERIFIED",
  "message": "Your account is pending verification. Please wait for admin approval.",
  "timestamp": "2025-10-24T10:00:00Z",
  "path": "/api/auth/login/"
}
```

### 6. Permission Denied

**Request:**
```http
GET /api/auth/patient/profile/
Authorization: Bearer <doctor_token>
```

**Response:** `403 Forbidden`
```json
{
  "statusCode": 403,
  "errorCode": "PERMISSION_DENIED",
  "message": "Only patients can access this endpoint",
  "timestamp": "2025-10-24T10:00:00Z",
  "path": "/api/auth/patient/profile/"
}
```

### 7. Not Authenticated

**Request:**
```http
GET /api/auth/patient/profile/
```

**Response:** `401 Unauthorized`
```json
{
  "statusCode": 401,
  "errorCode": "NOT_AUTHENTICATED",
  "message": "Authentication credentials were not provided.",
  "timestamp": "2025-10-24T10:00:00Z",
  "path": "/api/auth/patient/profile/"
}
```

### 8. Resource Not Found

**Request:**
```http
GET /api/auth/patient/profile/
Authorization: Bearer <valid_patient_token_without_profile>
```

**Response:** `404 Not Found`
```json
{
  "statusCode": 404,
  "errorCode": "PROFILE_NOT_FOUND",
  "message": "Patient profile not found",
  "timestamp": "2025-10-24T10:00:00Z",
  "path": "/api/auth/patient/profile/"
}
```

### 9. Account Deactivated

**Request:**
```http
POST /api/auth/login/
Content-Type: application/json

{
  "email": "deactivated@example.com",
  "password": "correctpassword"
}
```

**Response:** `401 Unauthorized`
```json
{
  "statusCode": 401,
  "errorCode": "ACCOUNT_DEACTIVATED",
  "message": "Account is deactivated",
  "timestamp": "2025-10-24T10:00:00Z",
  "path": "/api/auth/login/"
}
```

## Client-Side Error Handling

### JavaScript Example

```javascript
async function registerUser(userData) {
  try {
    const response = await fetch('/api/auth/register/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(userData),
    });

    if (!response.ok) {
      const error = await response.json();

      // Handle based on error code
      switch (error.errorCode) {
        case 'EMAIL_ALREADY_EXISTS':
          showError('This email is already registered. Please login instead.');
          break;

        case 'PASSWORD_MISMATCH':
          showError('Passwords do not match. Please try again.');
          break;

        case 'VALIDATION_ERROR':
          // Show field-specific errors
          if (error.details) {
            error.details.forEach(detail => {
              showFieldError(detail.field, detail.reason);
            });
          }
          break;

        default:
          showError(error.message);
      }

      return null;
    }

    return await response.json();
  } catch (err) {
    showError('Network error. Please try again.');
    return null;
  }
}
```

### Python/Requests Example

```python
import requests

def register_user(user_data):
    try:
        response = requests.post(
            'http://localhost:8000/api/auth/register/',
            json=user_data
        )

        if response.status_code >= 400:
            error = response.json()

            # Handle based on error code
            if error['errorCode'] == 'EMAIL_ALREADY_EXISTS':
                print('Email already registered')
            elif error['errorCode'] == 'VALIDATION_ERROR':
                for detail in error.get('details', []):
                    print(f"{detail['field']}: {detail['reason']}")
            else:
                print(f"Error: {error['message']}")

            return None

        return response.json()

    except requests.exceptions.RequestException as e:
        print(f'Network error: {e}')
        return None
```

## Best Practices

1. **Always check `errorCode`** for programmatic error handling
2. **Use `message`** for user-facing error messages
3. **Display `details`** for field-specific validation errors
4. **Log `timestamp` and `path`** for debugging
5. **Handle common error codes** gracefully in your UI
6. **Show generic message** for unexpected error codes
7. **Never expose `INTERNAL_SERVER_ERROR` details** to end users
