from fastapi import FastAPI, Depends, status
from sqlalchemy.orm import Session

from database import Base, engine, get_db
import crud
import schemas

app = FastAPI(
    title="Workshop Management API"
)

# Tạo bảng
Base.metadata.create_all(bind=engine)


# STUDENT
@app.post("/students", status_code=status.HTTP_201_CREATED)
def create_student(
    student: schemas.StudentCreate,
    db: Session = Depends(get_db)
):
    return crud.create_student(db, student)


@app.get("/students")
def get_students(
    db: Session = Depends(get_db)
):
    return crud.get_all_students(db)


# WORKSHOP
@app.post("/workshops", status_code=status.HTTP_201_CREATED)
def create_workshop(
    workshop: schemas.WorkshopCreate,
    db: Session = Depends(get_db)
):
    return crud.create_workshop(db, workshop)

@app.get("/workshops")
def get_workshops(
    db: Session = Depends(get_db)
):
    return crud.get_all_workshops(db)


@app.get("/workshops/{workshop_id}")
def get_workshop(
    workshop_id: int,
    db: Session = Depends(get_db)
):
    return crud.get_workshop_by_id(db, workshop_id)


# REGISTRATION
@app.post("/registrations", status_code=status.HTTP_201_CREATED)
def create_registration(
    registration: schemas.RegistrationCreate,
    db: Session = Depends(get_db)
):
    return crud.create_registration(db, registration)


@app.get("/students/{student_id}/workshops")
def get_student_workshops(
    student_id: int,
    db: Session = Depends(get_db)
):
    return crud.get_student_workshops(db, student_id)


@app.get("/workshops/{workshop_id}/students")
def get_workshop_students(
    workshop_id: int,
    db: Session = Depends(get_db)
):
    return crud.get_workshop_students(db, workshop_id)


@app.put("/registrations/{registration_id}")
def cancel_registration(
    registration_id: int,
    db: Session = Depends(get_db)
):
    return crud.cancel_registration(db, registration_id)