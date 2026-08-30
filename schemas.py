from datetime import date, time

from pydantic import (
    BaseModel,
    EmailStr
)


# =========================================================
# LOGIN
# =========================================================

class LoginRequest(BaseModel):

    username: str

    password: str


# =========================================================
# PATIENT REGISTRATION
# =========================================================

class PatientRegisterRequest(BaseModel):

    username: str

    email: EmailStr

    password: str

    name: str

    date_of_birth: date | None = None

    gender: str | None = None

    phone: str | None = None

    address: str | None = None

    blood_group: str | None = None

    emergency_contact: str | None = None


# =========================================================
# DOCTOR CREATION
# =========================================================

class DoctorCreate(BaseModel):

    username: str

    email: EmailStr

    password: str

    name: str

    specialization: str

    qualification: str | None = None

    experience: int | None = None

    phone: str | None = None

    department: str | None = None

    consultation_fee: int | None = None


# =========================================================
# PATIENT CREATION BY ADMIN
# =========================================================

class PatientCreate(BaseModel):

    username: str

    email: EmailStr

    password: str

    name: str

    date_of_birth: date | None = None

    gender: str | None = None

    phone: str | None = None

    address: str | None = None

    blood_group: str | None = None

    emergency_contact: str | None = None


# =========================================================
# USER RESPONSE
# =========================================================

class UserResponse(BaseModel):

    id: int

    username: str

    email: str

    role: str

    class Config:
        from_attributes = True


# =========================================================
# PATIENT RESPONSE
# =========================================================

class PatientResponse(BaseModel):

    id: int

    user_id: int

    name: str

    date_of_birth: date | None

    gender: str | None

    phone: str | None

    address: str | None

    blood_group: str | None

    emergency_contact: str | None

    class Config:
        from_attributes = True


# =========================================================
# DOCTOR RESPONSE
# =========================================================

class DoctorResponse(BaseModel):

    id: int

    user_id: int

    name: str

    specialization: str

    qualification: str | None

    experience: int | None

    phone: str | None

    department: str | None

    consultation_fee: int | None

    class Config:
        from_attributes = True


# =========================================================
# DOCTOR SCHEDULE
# =========================================================

class ScheduleCreate(BaseModel):

    day: str

    start_time: time

    end_time: time

    is_available: bool = True


class ScheduleResponse(BaseModel):

    id: int

    doctor_id: int

    day: str

    start_time: time

    end_time: time

    is_available: bool

    class Config:
        from_attributes = True


# =========================================================
# AVAILABILITY SEARCH
# =========================================================

class AvailabilityRequest(BaseModel):

    specialization: str

    appointment_date: date


# =========================================================
# APPOINTMENT
# =========================================================

class AppointmentCreate(BaseModel):

    doctor_id: int

    appointment_date: date

    appointment_time: time

    reason: str | None = None


class AppointmentResponse(BaseModel):

    id: int

    patient_id: int

    doctor_id: int

    appointment_date: date

    appointment_time: time

    status: str

    reason: str | None

    class Config:
        from_attributes = True


# =========================================================
# MEDICAL RECORD
# =========================================================

class MedicalRecordCreate(BaseModel):

    patient_id: int

    diagnosis: str | None = None

    treatment: str | None = None

    prescription: str | None = None

    notes: str | None = None


class MedicalRecordResponse(BaseModel):

    id: int

    patient_id: int

    doctor_id: int

    diagnosis: str | None

    treatment: str | None

    prescription: str | None

    notes: str | None

    class Config:
        from_attributes = True