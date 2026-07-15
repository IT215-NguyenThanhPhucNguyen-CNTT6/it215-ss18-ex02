from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
import models

# --- STUDENT SERVICES ---

def create_student(db: Session, student_code: str, full_name: str, email: str, status_val: str = "ACTIVE"):
    existing_code = db.query(models.Student).filter(models.Student.student_code == student_code).first()
    if existing_code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student code already exists"
        )
    
    existing_email = db.query(models.Student).filter(models.Student.email == email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    new_student = models.Student(
        student_code=student_code,
        full_name=full_name,
        email=email,
        status=status_val
    )
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student

def get_all_students(db: Session):
    return db.query(models.Student).all()


# --- WORKSHOP SERVICES ---

def create_workshop(db: Session, title: str, description: str, maximum_participants: int, start_time: datetime, status_val: str = "OPEN"):
    new_workshop = models.Workshop(
        title=title,
        description=description,
        maximum_participants=maximum_participants,
        start_time=start_time,
        status=status_val
    )
    db.add(new_workshop)
    db.commit()
    db.refresh(new_workshop)
    return new_workshop

def get_all_workshops(db: Session):
    return db.query(models.Workshop).all()

def get_workshop_by_id(db: Session, workshop_id: int):
    workshop = db.query(models.Workshop).filter(models.Workshop.id == workshop_id).first()
    if not workshop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workshop not found"
        )
    return workshop


# --- REGISTRATION SERVICES ---

def register_workshop(db: Session, student_id: int, workshop_id: int):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    workshop = db.query(models.Workshop).filter(models.Workshop.id == workshop_id).first()
    if not workshop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workshop not found"
        )

    if student.status != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only active students can register for workshops"
        )

    if workshop.status != "OPEN":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot register. Workshop status is {workshop.status}"
        )

    if datetime.now() >= workshop.start_time:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot register. The workshop has already started"
        )

    existing_registration = db.query(models.Registration).filter(
        models.Registration.student_id == student_id,
        models.Registration.workshop_id == workshop_id
    ).first()

    if existing_registration:
        if existing_registration.status == "CONFIRMED":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student is already registered for this workshop"
            )
        else:
            existing_registration.status = "CONFIRMED"
            existing_registration.registered_at = datetime.now()
            db.commit()
            db.refresh(existing_registration)
            return existing_registration

    active_registrations_count = db.query(models.Registration).filter(
        models.Registration.workshop_id == workshop_id,
        models.Registration.status == "CONFIRMED"
    ).count()

    if active_registrations_count >= workshop.maximum_participants:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workshop is already full"
        )

    new_reg = models.Registration(
        student_id=student_id,
        workshop_id=workshop_id,
        registered_at=datetime.now(),
        status="CONFIRMED"
    )
    db.add(new_reg)
    db.commit()
    db.refresh(new_reg)
    return new_reg

def cancel_registration(db: Session, registration_id: int):
    reg = db.query(models.Registration).filter(models.Registration.id == registration_id).first()
    if not reg:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found"
        )
    
    if reg.status == "CANCELLED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Registration is already cancelled"
        )

    reg.status = "CANCELLED"
    db.commit()
    db.refresh(reg)
    return reg


# --- REPORT SERVICES (NHÓM THÔNG TIN ĐĂNG KÝ) ---

def get_student_workshops_report(db: Session, student_id: int):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    confirmed_regs = db.query(models.Registration).filter(
        models.Registration.student_id == student_id,
        models.Registration.status == "CONFIRMED"
    ).all()

    workshops_list = [
        {
            "id": r.workshop.id,
            "title": r.workshop.title,
            "description": r.workshop.description,
            "start_time": r.workshop.start_time
        }
        for r in confirmed_regs
    ]

    return {
        "student_id": student.id,
        "student_code": student.student_code,
        "full_name": student.full_name,
        "workshops": workshops_list
    }

def get_workshop_students_report(db: Session, workshop_id: int):
    workshop = db.query(models.Workshop).filter(models.Workshop.id == workshop_id).first()
    if not workshop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workshop not found"
        )

    confirmed_regs = db.query(models.Registration).filter(
        models.Registration.workshop_id == workshop_id,
        models.Registration.status == "CONFIRMED"
    ).all()

    students_list = [
        {
            "id": r.student.id,
            "student_code": r.student.student_code,
            "full_name": r.student.full_name,
            "email": r.student.email
        }
        for r in confirmed_regs
    ]

    return {
        "workshop_id": workshop.id,
        "title": workshop.title,
        "maximum_participants": workshop.maximum_participants,
        "enrolled_count": len(students_list),
        "students": students_list
    }