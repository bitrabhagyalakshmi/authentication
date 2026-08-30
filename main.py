from datetime import datetime, timedelta

import os

from fastapi import (
    FastAPI,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from dotenv import load_dotenv

from database import (
    Base,
    engine,
    get_db
)

from models import (
    User,
    Patient,
    Doctor,
    DoctorSchedule,
    Appointment,
    MedicalRecord
)

from schemas import (
    LoginRequest,
    PatientRegisterRequest,
    PatientCreate,
    PatientResponse,
    DoctorCreate,
    DoctorResponse,
    ScheduleCreate,
    ScheduleResponse,
    AvailabilityRequest,
    AppointmentCreate,
    AppointmentResponse,
    MedicalRecordCreate,
    MedicalRecordResponse,
    UserResponse
)

from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
    require_role
)


load_dotenv()


# =========================================================
# CREATE DATABASE TABLES
# =========================================================

Base.metadata.create_all(
    bind=engine
)


# =========================================================
# FASTAPI APPLICATION
# =========================================================

app = FastAPI(
    title="Patient Care Management System",
    description="Hospital Patient Care, Doctor Scheduling and Appointment System",
    version="1.0"
)


# =========================================================
# CREATE DEFAULT ADMIN
# =========================================================

def create_default_admin():

    db = next(get_db())

    try:

        admin_username = os.getenv(
            "ADMIN_USERNAME",
            "admin"
        )

        admin_email = os.getenv(
            "ADMIN_EMAIL",
            "admin@hospital.com"
        )

        admin_password = os.getenv(
            "ADMIN_PASSWORD",
            "Admin@123"
        )

        existing_admin = db.query(User).filter(
            User.username == admin_username
        ).first()

        if not existing_admin:

            admin = User(
                username=admin_username,
                email=admin_email,
                password_hash=hash_password(
                    admin_password
                ),
                role="admin"
            )

            db.add(admin)

            db.commit()

            print(
                "Default admin account created."
            )

    finally:

        db.close()


create_default_admin()


# =========================================================
# HOME
# =========================================================

@app.get("/")
def home():

    return {
        "message": "Patient Care Management System is running",
        "docs": "/docs"
    }


# =========================================================
# PATIENT REGISTRATION
# PUBLIC
# =========================================================

@app.post(
    "/register",
    response_model=PatientResponse
)
def register_patient(
    data: PatientRegisterRequest,
    db: Session = Depends(get_db)
):

    existing_user = db.query(User).filter(
        (User.username == data.username) |
        (User.email == data.email)
    ).first()

    if existing_user:

        raise HTTPException(
            status_code=400,
            detail="Username or email already exists"
        )

    user = User(
        username=data.username,
        email=data.email,
        password_hash=hash_password(
            data.password
        ),
        role="patient"
    )

    db.add(user)

    db.commit()

    db.refresh(user)

    patient = Patient(
        user_id=user.id,
        name=data.name,
        date_of_birth=data.date_of_birth,
        gender=data.gender,
        phone=data.phone,
        address=data.address,
        blood_group=data.blood_group,
        emergency_contact=data.emergency_contact
    )

    db.add(patient)

    db.commit()

    db.refresh(patient)

    return patient


# =========================================================
# LOGIN
# =========================================================

@app.post("/login")
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.username == data.username
    ).first()

    if not user:

        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    if not verify_password(
        data.password,
        user.password_hash
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    token = create_access_token({
        "sub": user.username,
        "role": user.role
    })

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer",
        "role": user.role
    }


# =========================================================
# CURRENT USER
# =========================================================

@app.get(
    "/me",
    response_model=UserResponse
)
def current_user(
    user: User = Depends(
        get_current_user
    )
):

    return user


# =========================================================
# ADMIN DASHBOARD
# =========================================================

@app.get("/admin/dashboard")
def admin_dashboard(
    admin: User = Depends(
        require_role("admin")
    )
):

    return {
        "message": "Welcome Admin",
        "username": admin.username,
        "role": admin.role
    }


# =========================================================
# DOCTOR DASHBOARD
# =========================================================

@app.get("/doctor/dashboard")
def doctor_dashboard(
    doctor: User = Depends(
        require_role("doctor")
    )
):

    return {
        "message": "Welcome Doctor",
        "username": doctor.username,
        "role": doctor.role
    }


# =========================================================
# PATIENT DASHBOARD
# =========================================================

@app.get("/patient/dashboard")
def patient_dashboard(
    patient: User = Depends(
        require_role("patient")
    )
):

    return {
        "message": "Welcome Patient",
        "username": patient.username,
        "role": patient.role
    }


# =========================================================
# ADMIN CREATES PATIENT
# =========================================================

@app.post(
    "/admin/patients",
    response_model=PatientResponse
)
def admin_create_patient(
    data: PatientCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(
        require_role("admin")
    )
):

    existing = db.query(User).filter(
        (User.username == data.username) |
        (User.email == data.email)
    ).first()

    if existing:

        raise HTTPException(
            status_code=400,
            detail="Username or email already exists"
        )

    user = User(
        username=data.username,
        email=data.email,
        password_hash=hash_password(
            data.password
        ),
        role="patient"
    )

    db.add(user)

    db.commit()

    db.refresh(user)

    patient = Patient(
        user_id=user.id,
        name=data.name,
        date_of_birth=data.date_of_birth,
        gender=data.gender,
        phone=data.phone,
        address=data.address,
        blood_group=data.blood_group,
        emergency_contact=data.emergency_contact
    )

    db.add(patient)

    db.commit()

    db.refresh(patient)

    return patient


# =========================================================
# GET ALL PATIENTS
# ADMIN / DOCTOR
# =========================================================

@app.get(
    "/patients",
    response_model=list[PatientResponse]
)
def get_all_patients(
    db: Session = Depends(get_db),
    user: User = Depends(
        get_current_user
    )
):

    if user.role not in [
        "admin",
        "doctor"
    ]:

        raise HTTPException(
            status_code=403,
            detail="Only admin and doctor can view patients"
        )

    return db.query(Patient).all()


# =========================================================
# GET PATIENT
# =========================================================

@app.get(
    "/patients/{patient_id}",
    response_model=PatientResponse
)
def get_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(
        get_current_user
    )
):

    patient = db.query(Patient).filter(
        Patient.id == patient_id
    ).first()

    if not patient:

        raise HTTPException(
            status_code=404,
            detail="Patient not found"
        )

    if user.role == "patient":

        if patient.user_id != user.id:

            raise HTTPException(
                status_code=403,
                detail="You can only view your own profile"
            )

    elif user.role not in [
        "admin",
        "doctor"
    ]:

        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    return patient


# =========================================================
# ADMIN CREATES DOCTOR
# =========================================================

@app.post(
    "/admin/doctors",
    response_model=DoctorResponse
)
def create_doctor(
    data: DoctorCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(
        require_role("admin")
    )
):

    existing = db.query(User).filter(
        (User.username == data.username) |
        (User.email == data.email)
    ).first()

    if existing:

        raise HTTPException(
            status_code=400,
            detail="Username or email already exists"
        )

    user = User(
        username=data.username,
        email=data.email,
        password_hash=hash_password(
            data.password
        ),
        role="doctor"
    )

    db.add(user)

    db.commit()

    db.refresh(user)

    doctor = Doctor(
        user_id=user.id,
        name=data.name,
        specialization=data.specialization,
        qualification=data.qualification,
        experience=data.experience,
        phone=data.phone,
        department=data.department,
        consultation_fee=data.consultation_fee
    )

    db.add(doctor)

    db.commit()

    db.refresh(doctor)

    return doctor


# =========================================================
# GET ALL DOCTORS
# PUBLIC
# =========================================================

@app.get(
    "/doctors",
    response_model=list[DoctorResponse]
)
def get_doctors(
    db: Session = Depends(get_db)
):

    return db.query(Doctor).all()


# =========================================================
# GET DOCTOR
# =========================================================

@app.get(
    "/doctors/{doctor_id}",
    response_model=DoctorResponse
)
def get_doctor(
    doctor_id: int,
    db: Session = Depends(get_db)
):

    doctor = db.query(Doctor).filter(
        Doctor.id == doctor_id
    ).first()

    if not doctor:

        raise HTTPException(
            status_code=404,
            detail="Doctor not found"
        )

    return doctor


# =========================================================
# CREATE DOCTOR SCHEDULE
# ADMIN ONLY
# =========================================================

@app.post(
    "/admin/doctors/{doctor_id}/schedule",
    response_model=ScheduleResponse
)
def create_schedule(
    doctor_id: int,
    data: ScheduleCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(
        require_role("admin")
    )
):

    doctor = db.query(Doctor).filter(
        Doctor.id == doctor_id
    ).first()

    if not doctor:

        raise HTTPException(
            status_code=404,
            detail="Doctor not found"
        )

    valid_days = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ]

    if data.day.capitalize() not in valid_days:

        raise HTTPException(
            status_code=400,
            detail="Invalid day"
        )

    if data.start_time >= data.end_time:

        raise HTTPException(
            status_code=400,
            detail="Start time must be before end time"
        )

    schedule = DoctorSchedule(
        doctor_id=doctor_id,
        day=data.day.capitalize(),
        start_time=data.start_time,
        end_time=data.end_time,
        is_available=data.is_available
    )

    db.add(schedule)

    db.commit()

    db.refresh(schedule)

    return schedule


# =========================================================
# GET DOCTOR SCHEDULE
# PUBLIC
# =========================================================

@app.get(
    "/doctors/{doctor_id}/schedule",
    response_model=list[ScheduleResponse]
)
def get_schedule(
    doctor_id: int,
    db: Session = Depends(get_db)
):

    doctor = db.query(Doctor).filter(
        Doctor.id == doctor_id
    ).first()

    if not doctor:

        raise HTTPException(
            status_code=404,
            detail="Doctor not found"
        )

    return db.query(
        DoctorSchedule
    ).filter(
        DoctorSchedule.doctor_id == doctor_id
    ).all()


# =========================================================
# FIND AVAILABLE DOCTORS AND SLOTS
# =========================================================

@app.post("/available-doctors")
def find_available_doctors(
    data: AvailabilityRequest,
    db: Session = Depends(get_db)
):

    day_name = data.appointment_date.strftime(
        "%A"
    )

    doctors = db.query(Doctor).filter(
        Doctor.specialization.ilike(
            data.specialization
        )
    ).all()

    result = []

    for doctor in doctors:

        schedules = db.query(
            DoctorSchedule
        ).filter(
            DoctorSchedule.doctor_id == doctor.id,
            DoctorSchedule.day == day_name,
            DoctorSchedule.is_available == True
        ).all()

        for schedule in schedules:

            current_time = datetime.combine(
                data.appointment_date,
                schedule.start_time
            )

            end_time = datetime.combine(
                data.appointment_date,
                schedule.end_time
            )

            while current_time < end_time:

                slot = current_time.time()

                booked = db.query(
                    Appointment
                ).filter(
                    Appointment.doctor_id == doctor.id,
                    Appointment.appointment_date == data.appointment_date,
                    Appointment.appointment_time == slot,
                    Appointment.status == "booked"
                ).first()

                if not booked:

                    result.append({
                        "doctor_id": doctor.id,
                        "doctor_name": doctor.name,
                        "specialization": doctor.specialization,
                        "department": doctor.department,
                        "appointment_date": data.appointment_date,
                        "available_time": slot
                    })

                current_time += timedelta(
                    minutes=30
                )

    return {
        "message": (
            "Available doctors and "
            "appointment slots"
        ),
        "slots": result
    }


# =========================================================
# BOOK APPOINTMENT
# PATIENT ONLY
# =========================================================

@app.post(
    "/appointments",
    response_model=AppointmentResponse
)
def book_appointment(
    data: AppointmentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(
        require_role("patient")
    )
):

    patient = db.query(Patient).filter(
        Patient.user_id == user.id
    ).first()

    if not patient:

        raise HTTPException(
            status_code=404,
            detail="Patient profile not found"
        )

    doctor = db.query(Doctor).filter(
        Doctor.id == data.doctor_id
    ).first()

    if not doctor:

        raise HTTPException(
            status_code=404,
            detail="Doctor not found"
        )

    day_name = data.appointment_date.strftime(
        "%A"
    )

    schedule = db.query(
        DoctorSchedule
    ).filter(
        DoctorSchedule.doctor_id == doctor.id,
        DoctorSchedule.day == day_name,
        DoctorSchedule.is_available == True,
        DoctorSchedule.start_time <= data.appointment_time,
        DoctorSchedule.end_time > data.appointment_time
    ).first()

    if not schedule:

        raise HTTPException(
            status_code=400,
            detail="Doctor is not available at this time"
        )

    existing = db.query(
        Appointment
    ).filter(
        Appointment.doctor_id == doctor.id,
        Appointment.appointment_date == data.appointment_date,
        Appointment.appointment_time == data.appointment_time,
        Appointment.status == "booked"
    ).first()

    if existing:

        raise HTTPException(
            status_code=400,
            detail="This appointment slot is already booked"
        )

    appointment = Appointment(
        patient_id=patient.id,
        doctor_id=doctor.id,
        appointment_date=data.appointment_date,
        appointment_time=data.appointment_time,
        reason=data.reason,
        status="booked"
    )

    db.add(appointment)

    db.commit()

    db.refresh(appointment)

    return appointment


# =========================================================
# MY APPOINTMENTS
# =========================================================

@app.get(
    "/my-appointments",
    response_model=list[AppointmentResponse]
)
def get_my_appointments(
    db: Session = Depends(get_db),
    user: User = Depends(
        get_current_user
    )
):

    if user.role == "patient":

        patient = db.query(Patient).filter(
            Patient.user_id == user.id
        ).first()

        if not patient:

            return []

        return db.query(
            Appointment
        ).filter(
            Appointment.patient_id == patient.id
        ).all()

    if user.role == "doctor":

        doctor = db.query(Doctor).filter(
            Doctor.user_id == user.id
        ).first()

        if not doctor:

            return []

        return db.query(
            Appointment
        ).filter(
            Appointment.doctor_id == doctor.id
        ).all()

    if user.role == "admin":

        return db.query(
            Appointment
        ).all()

    raise HTTPException(
        status_code=403,
        detail="Access denied"
    )


# =========================================================
# CREATE MEDICAL RECORD
# DOCTOR ONLY
# =========================================================

@app.post(
    "/medical-records",
    response_model=MedicalRecordResponse
)
def create_medical_record(
    data: MedicalRecordCreate,
    db: Session = Depends(get_db),
    user: User = Depends(
        require_role("doctor")
    )
):

    doctor = db.query(Doctor).filter(
        Doctor.user_id == user.id
    ).first()

    if not doctor:

        raise HTTPException(
            status_code=404,
            detail="Doctor profile not found"
        )

    patient = db.query(Patient).filter(
        Patient.id == data.patient_id
    ).first()

    if not patient:

        raise HTTPException(
            status_code=404,
            detail="Patient not found"
        )

    record = MedicalRecord(
        patient_id=data.patient_id,
        doctor_id=doctor.id,
        diagnosis=data.diagnosis,
        treatment=data.treatment,
        prescription=data.prescription,
        notes=data.notes
    )

    db.add(record)

    db.commit()

    db.refresh(record)

    return record


# =========================================================
# GET PATIENT MEDICAL RECORDS
# =========================================================

@app.get(
    "/patients/{patient_id}/medical-records",
    response_model=list[MedicalRecordResponse]
)
def get_medical_records(
    patient_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(
        get_current_user
    )
):

    patient = db.query(Patient).filter(
        Patient.id == patient_id
    ).first()

    if not patient:

        raise HTTPException(
            status_code=404,
            detail="Patient not found"
        )

    if user.role == "patient":

        if patient.user_id != user.id:

            raise HTTPException(
                status_code=403,
                detail="Access denied"
            )

    elif user.role not in [
        "admin",
        "doctor"
    ]:

        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    return db.query(
        MedicalRecord
    ).filter(
        MedicalRecord.patient_id == patient_id
    ).all()