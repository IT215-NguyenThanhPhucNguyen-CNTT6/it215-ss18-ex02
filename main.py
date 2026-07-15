from fastapi import FastAPI, Depends, status
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from database import engine, get_db
import models
import services

models.Base.metadata.create_all(bind=engine)

app = FastAPI()


class StudentCreate(BaseModel):
    student_code: str
    full_name: str
    email: EmailStr
    status: Optional[str] = "ACTIVE"

class WorkshopCreate(BaseModel):
    title: str
    description: Optional[str] = None
    maximum_participants: int
    start_time: datetime
    status: Optional[str] = "OPEN"

class RegistrationRequest(BaseModel):
    student_id: int
    workshop_id: int



@app.post("/students", status_code=status.HTTP_201_CREATED)
def add_student(payload: StudentCreate, db: Session = Depends(get_db)):
    return services.create_student(
        db=db,
        student_code=payload.student_code,
        full_name=payload.full_name,
        email=payload.email,
        status_val=payload.status
    )

@app.get("/students")
def list_students(db: Session = Depends(get_db)):
    return services.get_all_students(db=db)


@app.post("/workshops", status_code=status.HTTP_201_CREATED)
def add_workshop(payload: WorkshopCreate, db: Session = Depends(get_db)):
    return services.create_workshop(
        db=db,
        title=payload.title,
        description=payload.description,
        maximum_participants=payload.maximum_participants,
        start_time=payload.start_time,
        status_val=payload.status
    )

@app.get("/workshops")
def list_workshops(db: Session = Depends(get_db)):
    return services.get_all_workshops(db=db)

@app.get("/workshops/{id}")
def detail_workshop(id: int, db: Session = Depends(get_db)):
    return services.get_workshop_by_id(db=db, workshop_id=id)


# 3. Đăng ký & hủy đăng ký workshop
@app.post("/registrations", status_code=status.HTTP_201_CREATED)
def create_registration(payload: RegistrationRequest, db: Session = Depends(get_db)):
    return services.register_workshop(
        db=db,
        student_id=payload.student_id,
        workshop_id=payload.workshop_id
    )

@app.put("/registrations/{id}/cancel")
def cancel_registration_endpoint(id: int, db: Session = Depends(get_db)):
    return services.cancel_registration(db=db, registration_id=id)


# 4. API Truy xuất thông tin nâng cao
@app.get("/students/{id}/workshops")
def get_student_workshops(id: int, db: Session = Depends(get_db)):
    return services.get_student_workshops_report(db=db, student_id=id)

@app.get("/workshops/{id}/students")
def get_workshop_students(id: int, db: Session = Depends(get_db)):
    return services.get_workshop_students_report(db=db, workshop_id=id)