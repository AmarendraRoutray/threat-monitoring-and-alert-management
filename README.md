# Threat Monitoring & Alert Management Backend

## Project Overview

This project is a backend API system for a **Threat Monitoring and Alert Management Platform**.  
It allows authenticated systems to ingest security threat events, automatically generates alerts for high-risk events, and provides role-based access to view and manage alerts.

The backend is designed to integrate with external systems such as firewalls, SIEM tools, IDS/IPS, or AI-based threat detectors.

---

## Features

- JWT-based authentication
- Role-based access control (Admin, Analyst)
- Threat event ingestion API
- Automatic alert generation for High/Critical severity events
- Alert listing with filtering and pagination
- Admin-only alert status updates
- Secure and REST-compliant API design

---

## Tech Stack

- Python
- Django
- Django REST Framework
- SimpleJWT (JWT Authentication)
- SQLite (local development)

---

## System Design

- **CustomUser** model is used for authentication and role management.
- **ThreatEvent** represents incoming security events from external systems.
- **Alert** is a derived entity created automatically when event severity is high or critical.
- Alert creation logic is handled at the model/signal level.
- APIs are kept thin, with permissions enforcing access control.

---

## Authentication & Roles

### Authentication
- JWT-based authentication
- All protected APIs require a valid JWT access token

### Roles

#### Admin
- Create users
- Ingest threat events
- View alerts
- Update alert status

#### Analyst
- Read-only access to alerts

Superusers are treated as Admin users.


## Setup Instructions
# Clone the repository
git clone https://github.com/AmarendraRoutray/threat-monitoring-and-alert-management
cd threat-monitoring-system

# Create and activate virtual environment
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create admin user
python manage.py createsuperuser

# Start development server
python manage.py runserver
---

## API Endpoints
### Base URL
http://127.0.0.1:8000/api


---

### 1. Login (JWT Authentication)

**Endpoint**
POST /login
**Payload**
{
  "username": "analyst1",
  "password": "Test@123"
}
**Response**
{
  "success": true,
  "message": "Login successful",
  "tokens": {
    "refresh": "<refresh_token>",
    "access": "<access_token>"
  },
  "user": {
    "id": 6,
    "username": "analyst1",
    "role": "analyst"
  }
}

### 2. Create User (Admin only)
**Endpoint**
POST /users
**Payload**
{
  "username": "analyst2",
  "email": "analyst2@test.com",
  "password": "Test@123"
}
**Response**
{
  "success": true,
  "message": "User created successfully",
  "data": {
    "id": 7,
    "username": "analyst2",
    "email": "analyst2@test.com",
    "role": "analyst"
  }
}

### 3. Ingest Threat Event (Admin only)
**Endpoint**
POST /event

**Payload**
{
  "source_name": "Linux-Server-02",
  "event_type": "intrusion",
  "severity": "critical",
  "description": "Suspicious sudo command usage detected for non-admin user"
}

**Response**
{
  "success": true,
  "message": "Threat event created successfully",
  "data": {
    "id": 10,
    "source_name": "Linux-Server-02",
    "event_type": "intrusion",
    "severity": "critical",
    "description": "Suspicious sudo command usage detected for non-admin user",
    "timestamp": "2025-12-25T12:15:05.451849Z"
  }
}


### 4️. List Alerts (Admin & Analyst – Auth Required)
**Endpoint**
GET /alerts?page=1

**Response**
{
  "count": 13,
  "next": "http://127.0.0.1:8000/api/alerts?page=2",
  "previous": null,
  "results": [
    {
      "id": 3,
      "status": "open",
      "created_at": "2025-12-25T12:15:05.462837Z",
      "event": 10,
      "event_details": {
        "id": 10,
        "source_name": "Linux-Server-02",
        "event_type": "intrusion",
        "severity": "critical",
        "description": "Suspicious sudo command usage detected for non-admin user",
        "timestamp": "2025-12-25T12:15:05.451849Z"
      }
    }
  ],
  "success": true,
  "message": "Alerts list retrieved successfully"
}


### 5. Update Alert Status (Admin only)
**Endpoint**
PATCH /alerts/{id}

**Payload**
{
  "status": "resolved"
}

**Response**
{
  "success": true,
  "message": "Alert status updated successfully",
  "data": {
    "id": 8,
    "status": "resolved",
    "created_at": "2025-12-25T12:52:30.536199Z",
    "event": 15,
    "event_details": {
      "id": 15,
      "source_name": "Linux-Server-02",
      "event_type": "intrusion",
      "severity": "critical",
      "description": "Suspicious sudo command usage detected for non-admin user",
      "timestamp": "2025-12-25T12:52:30.524788Z"
    }
  }
}


### Alert Status Lifecycle
Alert status follows a one-way lifecycle:

**Open → Acknowledged → Resolved**
Status rollback is not allowed
Resolved alerts cannot be updated further