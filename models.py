from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from database import Base

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    student_code = Column(String, unique=True, nullable=False, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    status = Column(String, default="ACTIVE")  # ACTIVE, INACTIVE

    registrations = relationship("Registration", back_populates="student")


class Workshop(Base):
    __tablename__ = "workshops"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    maximum_participants = Column(Integer, nullable=False)
    status = Column(String, default="OPEN")  # DRAFT, OPEN, CLOSED, CANCELLED
    start_time = Column(DateTime, nullable=False)

    registrations = relationship("Registration", back_populates="workshop")


class Registration(Base):
    __tablename__ = "registrations"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    workshop_id = Column(Integer, ForeignKey("workshops.id"), nullable=False)
    registered_at = Column(DateTime, default=datetime.now)
    status = Column(String, default="CONFIRMED")  # CONFIRMED, CANCELLED

    student = relationship("Student", back_populates="registrations")
    workshop = relationship("Workshop", back_populates="registrations")

    __table_args__ = (
        UniqueConstraint("student_id", "workshop_id", name="uq_student_workshop_registration"),
    )