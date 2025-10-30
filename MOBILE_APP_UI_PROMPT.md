# Mobile App UI Development Prompt - CareSync Appointment Booking

## Project Overview
Build a mobile application (React Native/Flutter) for CareSync, a healthcare appointment booking system. The app has three user roles: **Patients**, **Doctors**, and **Admins**. This prompt focuses on implementing the appointment booking and management features.

---

## Backend API Specification

### Base URL
```
http://localhost:8000/api
```

### Authentication
- All endpoints require JWT authentication
- Use Bearer token in Authorization header: `Authorization: Bearer {access_token}`
- Tokens obtained from login endpoint: `POST /api/auth/login/`

### User Roles
- **patient**: Can search doctors, view available slots, book appointments, view their own appointments
- **doctor**: Can manage their availability schedule, view their appointments, update appointment status
- **admin**: Full access to all features

---

## API Endpoints Reference

### 1. Authentication Endpoints

#### Login
```http
POST /api/auth/login/
Content-Type: application/json

Request:
{
  "email": "user@example.com",
  "password": "password123"
}

Response: 200 OK
{
  "status_code": 200,
  "success": true,
  "data": {
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user": {
      "id": "uuid",
      "email": "user@example.com",
      "first_name": "John",
      "last_name": "Doe",
      "role": "patient",
      "profile_picture": "http://..."
    }
  },
  "message": "Login successful"
}
```

### 2. Doctor Availability Endpoints (For Doctors)

#### List Doctor's Availability
```http
GET /api/appointments/availability/
Authorization: Bearer {token}

Response: 200 OK
[
  {
    "id": 1,
    "doctor": 1,
    "doctor_name": "Dr. Jane Smith",
    "day_of_week": 0,
    "day_name": "Monday",
    "start_time": "09:00:00",
    "end_time": "17:00:00",
    "slot_duration": 30,
    "consultation_type": "online",
    "consultation_type_display": "Online",
    "is_active": true,
    "created_at": "2025-10-29T10:00:00Z",
    "updated_at": "2025-10-29T10:00:00Z"
  }
]
```

#### Create Availability (Doctor Only)
```http
POST /api/appointments/availability/
Authorization: Bearer {doctor_token}
Content-Type: application/json

Request:
{
  "day_of_week": 0,        // 0=Monday, 6=Sunday
  "start_time": "09:00:00",
  "end_time": "17:00:00",
  "slot_duration": 30,     // minutes
  "consultation_type": "online",  // or "in_person"
  "is_active": true
}

Response: 201 Created
{
  "message": "Availability created successfully",
  "data": { /* availability object */ }
}
```

#### Update Availability
```http
PATCH /api/appointments/availability/{id}/
Authorization: Bearer {doctor_token}
Content-Type: application/json

Request:
{
  "is_active": false,
  "slot_duration": 45
}
```

#### Delete Availability
```http
DELETE /api/appointments/availability/{id}/
Authorization: Bearer {doctor_token}
```

### 3. Available Slots Endpoint (For Patients)

#### Get Available Time Slots
```http
GET /api/appointments/appointments/available-slots/?doctor_id={id}&date={YYYY-MM-DD}&consultation_type={type}
Authorization: Bearer {token}

Example:
GET /api/appointments/appointments/available-slots/?doctor_id=1&date=2025-11-04&consultation_type=online

Response: 200 OK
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
      },
      {
        "start_time": "10:00:00",
        "end_time": "10:30:00",
        "is_available": true
      }
    ]
  },
  "message": "Available slots retrieved successfully"
}

Error Response: 404 Not Found
{
  "status_code": 404,
  "success": false,
  "data": null,
  "message": "Doctor has no online availability on Tuesdays"
}
```

### 4. Appointment Endpoints

#### List Appointments
```http
GET /api/appointments/appointments/
Authorization: Bearer {token}

Response: 200 OK
[
  {
    "id": "uuid",
    "doctor": 1,
    "doctor_name": "Dr. Jane Smith",
    "patient": 1,
    "patient_name": "John Doe",
    "date": "2025-11-04",
    "start_time": "09:00:00",
    "end_time": "09:30:00",
    "consultation_type": "online",
    "consultation_type_display": "Online",
    "status": "pending",
    "status_display": "Pending",
    "reason": "Regular checkup",
    "notes": "",
    "created_at": "2025-10-29T10:00:00Z",
    "updated_at": "2025-10-29T10:00:00Z"
  }
]
```

#### Create Appointment (Patient)
```http
POST /api/appointments/appointments/
Authorization: Bearer {patient_token}
Content-Type: application/json

Request:
{
  "doctor": 1,
  "date": "2025-11-04",
  "start_time": "09:00:00",
  "end_time": "09:30:00",
  "consultation_type": "online",
  "reason": "Regular checkup"
}

Note: Patient field is auto-populated from logged-in user

Response: 201 Created
{
  "status_code": 201,
  "success": true,
  "data": { /* appointment object */ },
  "message": "Appointment created successfully"
}

Error Response: 400 Bad Request
{
  "status_code": 400,
  "success": false,
  "data": null,
  "message": {
    "start_time": ["This time slot is already booked"]
  }
}
```

#### Get Appointment Details
```http
GET /api/appointments/appointments/{id}/
Authorization: Bearer {token}
```

#### Update Appointment
```http
PATCH /api/appointments/appointments/{id}/
Authorization: Bearer {token}
Content-Type: application/json

Request (Doctor confirming):
{
  "status": "confirmed"
}

Request (Doctor adding notes):
{
  "notes": "Patient responded well to treatment.",
  "status": "completed"
}

Request (Patient cancelling):
{
  "status": "cancelled"
}
```

#### Delete Appointment
```http
DELETE /api/appointments/appointments/{id}/
Authorization: Bearer {token}
```

---

## UI/UX Requirements

### Design System
- **Color Scheme**: Healthcare/medical theme (blues, whites, greens)
- **Typography**: Clear, readable fonts (San Francisco/Roboto)
- **Accessibility**: WCAG 2.1 AA compliant
- **Responsive**: Support tablets and phones
- **Dark Mode**: Optional but recommended

### Common UI Components Needed

1. **Time Slot Grid Component**
   - Display available/unavailable slots
   - Visual distinction (green=available, gray=unavailable, blue=selected)
   - Tap to select/deselect
   - Show time range clearly

2. **Calendar Component**
   - Month view with date picker
   - Highlight dates with availability
   - Disable past dates
   - Show current selection

3. **Doctor Card Component**
   - Profile picture
   - Name and specialization
   - Experience years
   - Consultation fees
   - Rating (future feature)
   - Online/In-person availability badges

4. **Appointment Card Component**
   - Doctor/Patient info with avatar
   - Date and time prominently displayed
   - Status badge (pending/confirmed/completed/cancelled)
   - Consultation type icon
   - Action buttons based on status

5. **Status Badge Component**
   - Pending: Yellow/Orange
   - Confirmed: Green
   - Completed: Blue
   - Cancelled: Red

6. **Loading States**
   - Skeleton screens for lists
   - Shimmer effect for cards
   - Loading spinner for actions

7. **Empty States**
   - No appointments found
   - No available slots
   - No doctors available

8. **Error States**
   - Network error
   - Validation errors
   - Permission errors

---

## Screen-by-Screen Requirements

### PATIENT APP SCREENS

#### 1. Home Screen (Patient Dashboard)
**Purpose**: Main landing page after login

**UI Elements:**
- Welcome message with patient name
- Quick stats cards:
  - Upcoming appointments count
  - Last visit date
  - Next appointment countdown
- "Book New Appointment" prominent CTA button
- Recent appointments list (last 3)
- Quick access to profile

**API Calls:**
- `GET /api/appointments/appointments/` (filter: upcoming)

---

#### 2. Find Doctor Screen
**Purpose**: Search and browse doctors

**UI Elements:**
- Search bar (by name/specialization)
- Filter chips:
  - Specialization (Cardiology, Neurology, etc.)
  - Consultation type (Online, In-Person)
  - Availability (Today, This Week, etc.)
- Doctor cards list with:
  - Profile picture
  - Name and specialization
  - Years of experience
  - Consultation fee
  - Rating stars (future)
  - "View Profile" and "Book Appointment" buttons

**API Calls:**
- `GET /api/doctors/` (You'll need to implement this endpoint or use doctor data from appointment API)

**Navigation:**
- Tap doctor card → Doctor Profile Screen
- Tap "Book Appointment" → Select Date/Time Screen

---

#### 3. Doctor Profile Screen
**Purpose**: View detailed doctor information

**UI Elements:**
- Doctor banner:
  - Large profile picture
  - Name and specialization
  - License number
  - Years of experience
- About section (bio)
- Qualifications
- Consultation fees:
  - Online consultation: $XX
  - In-person consultation: $XX
- Availability badges (Online/In-Person)
- "Book Appointment" floating action button

**Navigation:**
- Tap "Book Appointment" → Select Date/Time Screen

---

#### 4. Select Date/Time Screen (Most Important!)
**Purpose**: Select appointment slot

**UI Elements:**

**Step 1: Select Date**
- Calendar component showing current month
- Highlight today
- Disable past dates
- Visual indicator for dates with availability (small dot)
- Selected date highlighted

**Step 2: Select Consultation Type**
- Radio buttons or segmented control:
  - 🖥️ Online Consultation ($XX)
  - 🏥 In-Person Consultation ($XX)
- Show fee for each type
- Disable unavailable types

**Step 3: Select Time Slot**
- Loading state while fetching slots
- Time slot grid (2-3 columns):
  - Show slots as cards
  - Available slots: white/blue with border, tappable
  - Unavailable slots: gray, disabled
  - Selected slot: solid blue background
  - Format: "9:00 AM - 9:30 AM"
- Error state if no slots available:
  - Message: "No slots available on this day"
  - Suggestion: "Try another date or consultation type"
- Empty state if doctor has no availability

**Step 4: Summary & Reason**
- Selected date and time displayed prominently
- Doctor info recap
- Consultation type and fee
- Text input: "Reason for visit" (multiline)
- "Confirm Booking" button

**API Calls:**
- `GET /api/appointments/appointments/available-slots/?doctor_id={id}&date={date}&consultation_type={type}`
- `POST /api/appointments/appointments/` (on confirm)

**Error Handling:**
- Date in past: Show toast "Cannot book past dates"
- No slots available: Show empty state with suggestion
- Slot already booked (race condition): Show error "This slot was just booked. Please select another."
- Network error: Show retry button

**Navigation:**
- Success → Appointment Confirmation Screen
- Failure → Stay on screen with error message

---

#### 5. Appointment Confirmation Screen
**Purpose**: Confirm successful booking

**UI Elements:**
- Success icon/animation (checkmark)
- "Appointment Booked Successfully!" heading
- Appointment details card:
  - Doctor name and specialization
  - Date and day
  - Time range
  - Consultation type
  - Appointment ID
- Action buttons:
  - "View Appointment" (primary)
  - "Back to Home" (secondary)
  - "Add to Calendar" (optional)

**Navigation:**
- "View Appointment" → Appointment Details Screen
- "Back to Home" → Home Screen

---

#### 6. My Appointments Screen
**Purpose**: View all appointments (past and upcoming)

**UI Elements:**
- Tabs:
  - Upcoming (default)
  - Past
  - Cancelled
- Sort/Filter options:
  - Date (newest/oldest)
  - Doctor name
  - Status
- Appointment cards list:
  - Doctor info with avatar
  - Date and time
  - Status badge
  - Consultation type icon
  - "View Details" button
- Pull to refresh
- Empty state: "No appointments found"

**API Calls:**
- `GET /api/appointments/appointments/` (filter by status and date)

**Navigation:**
- Tap card → Appointment Details Screen

---

#### 7. Appointment Details Screen (Patient View)
**Purpose**: View and manage specific appointment

**UI Elements:**
- Appointment ID
- Status badge (prominent)
- Doctor info card:
  - Profile picture
  - Name and specialization
  - "View Profile" link
- Appointment info:
  - Date and day
  - Time range
  - Consultation type with icon
  - Reason for visit
- If consultation_type is "online" and status is "confirmed":
  - "Join Video Call" button (future feature)
  - Meeting link/ID
- Action buttons based on status:
  - **Pending**: "Cancel Appointment" (red, outline)
  - **Confirmed**: "Cancel Appointment", "Reschedule" (future)
  - **Completed**: "Book Again", "Leave Review" (future)
  - **Cancelled**: "Book Again"
- Doctor's notes section (if status is completed)

**API Calls:**
- `GET /api/appointments/appointments/{id}/`
- `PATCH /api/appointments/appointments/{id}/` (for cancellation)

**Cancel Flow:**
- Show confirmation dialog
- "Are you sure you want to cancel?"
- "Yes, Cancel" / "No, Keep It"
- On confirm: Update status to "cancelled"
- Show success toast
- Navigate back

---

### DOCTOR APP SCREENS

#### 8. Doctor Dashboard
**Purpose**: Main landing page for doctors

**UI Elements:**
- Welcome message with doctor name
- Today's stats:
  - Total appointments today
  - Pending confirmations
  - Completed appointments
- Today's schedule:
  - Time-based list of appointments
  - Show patient name, time, consultation type
  - Quick actions: Confirm, View Details
- "Manage Availability" button
- Calendar view toggle

**API Calls:**
- `GET /api/appointments/appointments/?date={today}`

---

#### 9. Manage Availability Screen (Doctor Only)
**Purpose**: Set up weekly availability schedule

**UI Elements:**
- Week view with day cards:
  - Monday - Sunday
  - Each day shows existing availability slots
  - "Add Slot" button for each day
- Availability slot card:
  - Day name
  - Time range (e.g., "9:00 AM - 5:00 PM")
  - Slot duration (e.g., "30 minutes")
  - Consultation type badge
  - Toggle: Active/Inactive
  - Edit and Delete icons

**Add/Edit Availability Form:**
- Day of week selector
- Start time picker
- End time picker
- Slot duration dropdown (15, 20, 30, 45, 60 minutes)
- Consultation type selector (Online/In-Person)
- Active toggle
- "Save" button

**API Calls:**
- `GET /api/appointments/availability/`
- `POST /api/appointments/availability/`
- `PATCH /api/appointments/availability/{id}/`
- `DELETE /api/appointments/availability/{id}/`

**Validation:**
- End time must be after start time
- No overlapping slots for same day and consultation type
- Show error messages inline

---

#### 10. Doctor's Appointments Screen
**Purpose**: View and manage all appointments

**UI Elements:**
- Tabs:
  - Today (default)
  - Upcoming
  - Past
  - Pending
- Calendar view option (toggle)
- Appointment cards:
  - Patient info with avatar
  - Date and time
  - Status badge
  - Consultation type
  - Quick actions based on status:
    - **Pending**: "Confirm" (green), "Reject" (red)
    - **Confirmed**: "Complete", "Cancel"
    - **Completed**: "View Notes"
- Filter by consultation type

**API Calls:**
- `GET /api/appointments/appointments/`

---

#### 11. Appointment Details Screen (Doctor View)
**Purpose**: View and update appointment details

**UI Elements:**
- Appointment ID
- Status badge
- Patient info card:
  - Profile picture
  - Name and basic info (age, gender)
  - Contact info
  - Medical history link (future)
- Appointment info:
  - Date and time
  - Consultation type
  - Patient's reason for visit (prominent)
- Notes section:
  - Multiline text input
  - "Save Notes" button
  - Shows existing notes if any
- Action buttons based on status:
  - **Pending**: "Confirm Appointment" (primary), "Reject"
  - **Confirmed**: "Mark as Completed", "Cancel"
  - **Completed**: Edit notes only

**API Calls:**
- `GET /api/appointments/appointments/{id}/`
- `PATCH /api/appointments/appointments/{id}/`

**Status Update Flow:**
- Show confirmation dialog for important actions
- Update status via API
- Show success/error toast
- Refresh appointment data

---

## State Management

### Required State (Use Redux/MobX/Context API)

#### Auth State
```javascript
{
  isAuthenticated: boolean,
  user: {
    id: string,
    email: string,
    first_name: string,
    last_name: string,
    role: 'patient' | 'doctor' | 'admin',
    profile_picture: string
  },
  tokens: {
    access: string,
    refresh: string
  }
}
```

#### Appointments State (Patient)
```javascript
{
  appointments: {
    upcoming: Appointment[],
    past: Appointment[],
    cancelled: Appointment[],
    loading: boolean,
    error: string | null
  },
  availableSlots: {
    slots: Slot[],
    doctor: Doctor,
    date: string,
    consultation_type: string,
    loading: boolean,
    error: string | null
  },
  selectedSlot: Slot | null,
  bookingInProgress: boolean
}
```

#### Availability State (Doctor)
```javascript
{
  availabilities: Availability[],
  loading: boolean,
  error: string | null
}
```

---

## User Flows

### Patient Booking Flow
```
1. Home Screen
   ↓ Tap "Book Appointment"
2. Find Doctor Screen
   ↓ Search/Filter doctors
   ↓ Tap doctor
3. Doctor Profile Screen
   ↓ Tap "Book Appointment"
4. Select Date/Time Screen
   ↓ Select date
   ↓ Select consultation type
   ↓ Fetch available slots (API call)
   ↓ Select time slot
   ↓ Enter reason
   ↓ Tap "Confirm Booking" (API call)
5. Appointment Confirmation Screen
   ↓ Tap "View Appointment"
6. Appointment Details Screen
```

### Doctor Availability Setup Flow
```
1. Doctor Dashboard
   ↓ Tap "Manage Availability"
2. Manage Availability Screen
   ↓ Tap "Add Slot" for a day
3. Add Availability Form
   ↓ Fill in details
   ↓ Tap "Save" (API call)
4. Back to Manage Availability
   ↓ New slot appears in list
```

### Doctor Confirming Appointment Flow
```
1. Doctor Dashboard
   ↓ See pending appointment
   ↓ Tap appointment card
2. Appointment Details Screen
   ↓ Review patient info and reason
   ↓ Tap "Confirm Appointment" (API call)
   ↓ Status changes to "Confirmed"
```

---

## Error Handling & Edge Cases

### Network Errors
```javascript
// Show user-friendly messages
"Unable to connect. Please check your internet connection."

// Retry mechanism
- Show "Retry" button
- Auto-retry after delay (optional)
```

### Validation Errors
```javascript
// Display inline errors
{
  "start_time": ["This time slot is already booked"]
}
→ Show red text below time slot selector
```

### Loading States
```javascript
// Show skeleton screens while loading
- Gray placeholder cards
- Shimmer animation
- Loading spinner for buttons
```

### Empty States
```javascript
// No appointments
"You have no upcoming appointments"
[Book Appointment button]

// No available slots
"No slots available on this day"
"Try selecting a different date or consultation type"
```

### Race Conditions
```javascript
// Slot gets booked while user is confirming
→ Show error: "This slot was just booked. Please select another."
→ Refresh available slots
→ Keep user on same screen
```

---

## Technical Implementation Tips

### 1. API Client Setup
```javascript
// Create axios instance with interceptors
const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  headers: {
    'Content-Type': 'application/json'
  }
});

// Add auth token to all requests
api.interceptors.request.use(config => {
  const token = getAccessToken(); // from state/storage
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle token refresh on 401
api.interceptors.response.use(
  response => response,
  async error => {
    if (error.response?.status === 401) {
      // Refresh token logic
      const newToken = await refreshAccessToken();
      error.config.headers.Authorization = `Bearer ${newToken}`;
      return api.request(error.config);
    }
    return Promise.reject(error);
  }
);
```

### 2. Date Handling
```javascript
// Use date-fns or moment.js
import { format, parse, isAfter, startOfDay } from 'date-fns';

// Format date for API (YYYY-MM-DD)
const apiDate = format(selectedDate, 'yyyy-MM-dd');

// Disable past dates
const isPastDate = !isAfter(date, startOfDay(new Date()));
```

### 3. Slot Selection Logic
```javascript
// Parse time strings from API
const slots = apiSlots.map(slot => ({
  ...slot,
  startTime: parse(slot.start_time, 'HH:mm:ss', new Date()),
  endTime: parse(slot.end_time, 'HH:mm:ss', new Date()),
  displayTime: `${format(parse(slot.start_time, 'HH:mm:ss', new Date()), 'h:mm a')} - ${format(parse(slot.end_time, 'HH:mm:ss', new Date()), 'h:mm a')}`
}));

// Filter only available slots
const availableSlots = slots.filter(slot => slot.is_available);
```

### 4. Optimistic Updates
```javascript
// Update UI immediately, revert on error
async function cancelAppointment(appointmentId) {
  // Optimistic update
  dispatch(updateAppointmentStatus(appointmentId, 'cancelled'));

  try {
    await api.patch(`/appointments/appointments/${appointmentId}/`, {
      status: 'cancelled'
    });
    // Success - already updated
  } catch (error) {
    // Revert on error
    dispatch(revertAppointmentStatus(appointmentId));
    showError('Failed to cancel appointment');
  }
}
```

### 5. Real-time Updates (Future Enhancement)
```javascript
// Consider WebSocket for real-time slot updates
// Or polling every 30 seconds when on slot selection screen
useEffect(() => {
  if (isSlotSelectionScreenActive) {
    const interval = setInterval(() => {
      refreshAvailableSlots();
    }, 30000); // 30 seconds

    return () => clearInterval(interval);
  }
}, [isSlotSelectionScreenActive]);
```

---

## Performance Optimization

### 1. List Virtualization
```javascript
// Use FlatList (React Native) or FlutterListView for long lists
<FlatList
  data={appointments}
  renderItem={({ item }) => <AppointmentCard appointment={item} />}
  keyExtractor={item => item.id}
  initialNumToRender={10}
  maxToRenderPerBatch={10}
  windowSize={5}
/>
```

### 2. Image Optimization
```javascript
// Use cached images for avatars
<FastImage
  source={{ uri: doctor.profile_picture }}
  style={styles.avatar}
  resizeMode={FastImage.resizeMode.cover}
/>
```

### 3. Memoization
```javascript
// Memoize expensive computations
const sortedAppointments = useMemo(() => {
  return appointments.sort((a, b) =>
    new Date(a.date) - new Date(b.date)
  );
}, [appointments]);

// Memoize components
const AppointmentCard = React.memo(({ appointment }) => {
  // Component code
});
```

### 4. Lazy Loading
```javascript
// Load appointment details only when screen is opened
// Don't fetch all appointments at once, paginate if needed
```

---

## Testing Checklist

### Functional Testing
- [ ] User can login as patient
- [ ] User can login as doctor
- [ ] Patient can view list of doctors
- [ ] Patient can view doctor profile
- [ ] Patient can select date and see available slots
- [ ] Patient can book an available slot
- [ ] Booked slot appears in patient's appointments
- [ ] Booked slot appears in doctor's appointments
- [ ] Booked slot becomes unavailable for other patients
- [ ] Patient can cancel appointment
- [ ] Doctor can confirm appointment
- [ ] Doctor can add notes to completed appointment
- [ ] Doctor can create availability schedule
- [ ] Doctor can edit/delete availability
- [ ] Past dates are disabled
- [ ] Validation errors are shown clearly
- [ ] Success messages are shown

### Edge Case Testing
- [ ] Try to book a past date (should fail)
- [ ] Try to book already booked slot (should fail)
- [ ] Try to book outside doctor's availability (should fail)
- [ ] Check what happens when doctor has no availability
- [ ] Check what happens when all slots are booked
- [ ] Test with slow network (loading states)
- [ ] Test with no network (error states)
- [ ] Test with invalid tokens (redirect to login)
- [ ] Test race condition (two users booking same slot)

### UI/UX Testing
- [ ] All screens are responsive
- [ ] Touch targets are at least 44x44pt
- [ ] Contrast ratios meet accessibility standards
- [ ] Loading states are shown
- [ ] Error messages are user-friendly
- [ ] Success feedback is clear
- [ ] Back navigation works correctly
- [ ] Pull to refresh works
- [ ] Empty states are helpful

---

## Deliverables

### Phase 1: Core Booking Flow (MVP)
1. Patient login
2. Find doctor screen (basic list)
3. Doctor profile screen
4. Select date/time screen with slot selection
5. Appointment confirmation
6. My appointments screen
7. Appointment details with cancel

### Phase 2: Doctor Features
1. Doctor login
2. Doctor dashboard
3. Manage availability screen
4. Doctor's appointments screen
5. Appointment details with confirm/complete

### Phase 3: Enhancements
1. Search and filter doctors
2. Appointment rescheduling
3. Push notifications
4. Add to calendar
5. Video consultation integration
6. Rating and reviews
7. Payment integration

---

## Design Assets Needed

### Icons
- Calendar icon
- Clock icon
- Video call icon (online consultation)
- Hospital/clinic icon (in-person)
- Checkmark (success)
- X mark (cancelled)
- User/avatar placeholders
- Filter icon
- Search icon
- Add/plus icon
- Edit/pencil icon
- Delete/trash icon

### Illustrations
- Empty state illustrations:
  - No appointments
  - No doctors found
  - No slots available
- Success illustration (appointment booked)
- Error illustration (something went wrong)

### Colors
```
Primary: #2E7D32 (Green for healthcare)
Secondary: #1976D2 (Blue for trust)
Success: #4CAF50
Warning: #FF9800
Error: #F44336
Background: #F5F5F5
Card Background: #FFFFFF
Text Primary: #212121
Text Secondary: #757575

Status Colors:
- Pending: #FF9800 (Orange)
- Confirmed: #4CAF50 (Green)
- Completed: #2196F3 (Blue)
- Cancelled: #F44336 (Red)
```

---

## Sample Data Structure

### Doctor Object
```json
{
  "id": 1,
  "user": {
    "id": "uuid",
    "first_name": "Jane",
    "last_name": "Smith",
    "profile_picture": "url"
  },
  "specialization": "Cardiology",
  "license_number": "MD123456",
  "years_of_experience": 10,
  "qualification": "MBBS, MD Cardiology",
  "bio": "Experienced cardiologist...",
  "consultation_fee": 500.00,
  "online_consultation_fee": 300.00,
  "is_available_online": true,
  "is_available_inperson": true
}
```

### Appointment Object
```json
{
  "id": "uuid",
  "doctor": 1,
  "doctor_name": "Dr. Jane Smith",
  "patient": 1,
  "patient_name": "John Doe",
  "date": "2025-11-04",
  "start_time": "09:00:00",
  "end_time": "09:30:00",
  "consultation_type": "online",
  "status": "pending",
  "reason": "Regular checkup",
  "notes": "",
  "created_at": "2025-10-29T10:00:00Z"
}
```

---

## Priority Implementation Order

### Week 1: Foundation
1. Set up project structure
2. Implement authentication
3. Create reusable components (cards, buttons, inputs)
4. Set up API client
5. Implement state management

### Week 2: Patient Core Flow
1. Find doctor screen
2. Doctor profile screen
3. **Select date/time screen (MOST IMPORTANT)**
4. Appointment booking flow
5. Appointment confirmation

### Week 3: Patient Features
1. My appointments screen
2. Appointment details screen
3. Cancel appointment functionality
4. Error handling and loading states
5. Polish and bug fixes

### Week 4: Doctor Features
1. Doctor dashboard
2. Manage availability screen
3. Doctor's appointments screen
4. Confirm/complete appointment functionality
5. Polish and testing

---

## Success Metrics

### Functional
- [ ] User can complete entire booking flow in < 2 minutes
- [ ] 0 crashes during booking process
- [ ] API response time < 2 seconds for slot fetching
- [ ] 99% success rate for booking when slot is available

### UX
- [ ] < 3 taps from home to slot selection
- [ ] Clear visual feedback for all actions
- [ ] Error recovery without losing user's progress
- [ ] Intuitive navigation (user can figure it out without tutorial)

---

## Resources & References

### API Documentation
- Full API reference: See `api_tests_appointments_slots.http`
- Backend documentation: See `APPOINTMENT_SLOTS_IMPLEMENTATION.md`

### Design Inspiration
- Healthcare apps: Zocdoc, Practo, Doctolib
- Booking apps: Calendly, Booking.com
- Calendar UIs: Google Calendar, Apple Calendar

### Libraries to Consider
- **React Native**: react-navigation, react-native-calendars, react-native-fast-image
- **Flutter**: flutter_calendar, cached_network_image, provider/riverpod
- **Date handling**: date-fns or moment.js
- **HTTP client**: axios or fetch
- **State management**: Redux Toolkit, MobX, or Context API

---

## Questions to Answer Before Starting

1. **Platform**: React Native or Flutter?
2. **Target OS**: iOS, Android, or both?
3. **Min supported versions**: iOS 13+? Android 8+?
4. **Offline support needed**: Can users view past appointments offline?
5. **Push notifications**: When appointments are confirmed/cancelled?
6. **Deep linking**: Open specific appointment from notification?
7. **Analytics**: Track user behavior (appointment booking funnel)?
8. **Crash reporting**: Sentry? Firebase Crashlytics?
9. **Design system**: Material Design? Custom design?
10. **Testing**: Unit tests? E2E tests with Detox/Appium?

---

## Final Notes

This is a comprehensive prompt for building the UI. The **most critical screen** is the **Select Date/Time Screen** where users pick slots. Pay special attention to:

1. **Loading states** while fetching slots
2. **Error handling** when no slots available
3. **Visual distinction** between available/unavailable slots
4. **Race condition handling** when slot gets booked
5. **Clear feedback** when booking succeeds/fails

Focus on the patient booking flow first (Phase 1) as it's the core value proposition. Doctor features can come later.

Good luck with the implementation! 🚀
