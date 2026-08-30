from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    Time,
    Boolean,
    ForeignKey,
    Text
)

from sqlalchemy.orm import relationship

from database import Base


# =========================================================
# USER TABLE
# =========================================================

class User(Base):

    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    username = Column(
        String,
        unique=True,
        index=True,
        nullable=False
    )

    email = Column(
        String,
        unique=True,
        index=True,
        nullable=False
    )

    password_hash = Column(
        String,
        nullable=False
    )

    role = Column(
        String,
        nullable=False
    )

    doctor = relationship(
        "Doctor",
        back_populates="user",
        uselist=False
    )

    patient = relationship(
        "Patient",
        back_populates="user",
        uselist=False
    )


# =========================================================
# DOCTOR TABLE
# =========================================================

class Doctor(Base):

    __tablename__ = "doctors"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    name = Column(
        String,
        nullable=False
    )

    specialization = Column(
        String,
        nullable=False
    )

    qualification = Column(
        String
    )

    experience = Column(
        Integer
    )

    phone = Column(
        String
    )

    department = Column(
        String
    )

    consultation_fee = Column(
        Integer
    )

    user = relationship(
        "User",
        back_populates="doctor"
    )

    schedules = relationship(
        "DoctorSchedule",
        back_populates="doctor",
        cascade="all, delete-orphan"
    )

    appointments = relationship(
        "Appointment",
        back_populates="doctor"
    )


# =========================================================
# PATIENT TABLE
# =========================================================

class Patient(Base):

    __tablename__ = "patients"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    name = Column(
        String,
        nullable=False
    )

    date_of_birth = Column(
        Date
    )

    gender = Column(
        String
    )

    phone = Column(
        String
    )

    address = Column(
        String
    )

    blood_group = Column(
        String
    )

    emergency_contact = Column(
        String
    )

    user = relationship(
        "User",
        back_populates="patient"
    )

    appointments = relationship(
        "Appointment",
        back_populates="patient"
    )

    medical_records = relationship(
        "MedicalRecord",
        back_populates="patient"
    )


# =========================================================
# DOCTOR SCHEDULE TABLE
# =========================================================

class DoctorSchedule(Base):

    __tablename__ = "doctor_schedules"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    doctor_id = Column(
        Integer,
        ForeignKey("doctors.id"),
        nullable=False
    )

    day = Column(
        String,
        nullable=False
    )

    start_time = Column(
        Time,
        nullable=False
    )

    end_time = Column(
        Time,
        nullable=False
    )

    is_available = Column(
        Boolean,
        default=True
    )

    doctor = relationship(
        "Doctor",
        back_populates="schedules"
    )


# =========================================================
# APPOINTMENT TABLE
# =========================================================

class Appointment(Base):

    __tablename__ = "appointments"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    patient_id = Column(
        Integer,
        ForeignKey("patients.id"),
        nullable=False
    )

    doctor_id = Column(
        Integer,
        ForeignKey("doctors.id"),
        nullable=False
    )

    appointment_date = Column(
        Date,
        nullable=False
    )

    appointment_time = Column(
        Time,
        nullable=False
    )

    status = Column(
        String,
        default="booked"
    )

    reason = Column(
        String
    )

    patient = relationship(
        "Patient",
        back_populates="appointments"
    )

    doctor = relationship(
        "Doctor",
        back_populates="appointments"
    )


# =========================================================
# MEDICAL RECORD TABLE
# =========================================================

class MedicalRecord(Base):

    __tablename__ = "medical_records"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    patient_id = Column(
        Integer,
        ForeignKey("patients.id"),
        nullable=False
    )

    doctor_id = Column(
        Integer,
        ForeignKey("doctors.id"),
        nullable=False
    )

    diagnosis = Column(
        String
    )

    treatment = Column(
        Text
    )

    prescription = Column(
        Text
    )

    notes = Column(
        Text
    )

    patient = relationship(
        "Patient",
        back_populates="medical_records"
    )