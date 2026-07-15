from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime

from models import Student, Workshop, Registration
from schemas import StudentCreate, WorkshopCreate, RegistrationCreate

# STUDENT
def create_student(db: Session, student: StudentCreate):

    check_code = db.query(Student).filter(
        Student.student_code == student.student_code
    ).first()

    if check_code:
        raise HTTPException(
            status_code=400,
            detail="Student code already exists"
        )

    check_email = db.query(Student).filter(
        Student.email == student.email
    ).first()

    if check_email:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    new_student = Student(
        student_code=student.student_code,
        full_name=student.full_name,
        email=student.email,
        status=student.status
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return new_student


def get_all_students(db: Session):
    return db.query(Student).all()


def get_student_by_id(db: Session, student_id: int):

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student


# WORKSHOP
def create_workshop(db: Session, workshop: WorkshopCreate):

    new_workshop = Workshop(
        title=workshop.title,
        description=workshop.description,
        maximum_participants=workshop.maximum_participants,
        status=workshop.status,
        start_time=workshop.start_time
    )

    db.add(new_workshop)
    db.commit()
    db.refresh(new_workshop)

    return new_workshop


def get_all_workshops(db: Session):
    return db.query(Workshop).all()


def get_workshop_by_id(db: Session, workshop_id: int):

    workshop = db.query(Workshop).filter(
        Workshop.id == workshop_id
    ).first()

    if not workshop:
        raise HTTPException(
            status_code=404,
            detail="Workshop not found"
        )

    return workshop

# REGISTRATION
def create_registration(db: Session, registration: RegistrationCreate):

    # Kiểm tra sinh viên tồn tại
    student = db.query(Student).filter(
        Student.id == registration.student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Kiểm tra workshop tồn tại
    workshop = db.query(Workshop).filter(
        Workshop.id == registration.workshop_id
    ).first()

    if not workshop:
        raise HTTPException(
            status_code=404,
            detail="Workshop not found"
        )

    # Kiểm tra trạng thái sinh viên
    if student.status != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="Student is inactive"
        )

    # Kiểm tra workshop có mở không
    if workshop.status != "OPEN":
        raise HTTPException(
            status_code=400,
            detail="Workshop is closed"
        )

    # Kiểm tra workshop đã bắt đầu chưa
    if datetime.now() >= workshop.start_time:
        raise HTTPException(
            status_code=400,
            detail="Workshop has already started"
        )

    # Kiểm tra đăng ký trùng
    check_registration = db.query(Registration).filter(
        Registration.student_id == registration.student_id,
        Registration.workshop_id == registration.workshop_id,
        Registration.status == "REGISTERED"
    ).first()

    if check_registration:
        raise HTTPException(
            status_code=400,
            detail="Student already registered"
        )

    # Kiểm tra số lượng người đăng ký
    total = db.query(Registration).filter(
        Registration.workshop_id == registration.workshop_id,
        Registration.status == "REGISTERED"
    ).count()

    if total >= workshop.maximum_participants:
        raise HTTPException(
            status_code=400,
            detail="Workshop is full"
        )

    # Tạo đăng ký
    new_registration = Registration(
        student_id=registration.student_id,
        workshop_id=registration.workshop_id,
        registered_at=datetime.now(),
        status="REGISTERED"
    )

    db.add(new_registration)
    db.commit()
    db.refresh(new_registration)

    return new_registration

# DANH SÁCH WORKSHOP CỦA SINH VIÊN
def get_student_workshops(db: Session, student_id: int):

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    registrations = db.query(Registration).filter(
        Registration.student_id == student_id,
        Registration.status == "REGISTERED"
    ).all()

    workshops = []

    for registration in registrations:

        workshop = db.query(Workshop).filter(
            Workshop.id == registration.workshop_id
        ).first()

        if workshop:
            workshops.append({
                "id": workshop.id,
                "title": workshop.title,
                "status": workshop.status
            })

    return {
        "student_id": student.id,
        "student_name": student.full_name,
        "workshops": workshops
    }

# DANH SÁCH SINH VIÊN CỦA WORKSHOP
def get_workshop_students(db: Session, workshop_id: int):

    workshop = db.query(Workshop).filter(
        Workshop.id == workshop_id
    ).first()

    if not workshop:
        raise HTTPException(
            status_code=404,
            detail="Workshop not found"
        )

    registrations = db.query(Registration).filter(
        Registration.workshop_id == workshop_id,
        Registration.status == "REGISTERED"
    ).all()

    students = []

    for registration in registrations:

        student = db.query(Student).filter(
            Student.id == registration.student_id
        ).first()

        if student:
            students.append({
                "id": student.id,
                "student_code": student.student_code,
                "full_name": student.full_name
            })

    return {
        "workshop_id": workshop.id,
        "title": workshop.title,
        "students": students
    }


# HỦY ĐĂNG KÝ WORKSHOP
def cancel_registration(db: Session, registration_id: int):

    registration = db.query(Registration).filter(
        Registration.id == registration_id
    ).first()

    if not registration:
        raise HTTPException(
            status_code=404,
            detail="Registration not found"
        )

    registration.status = "CANCELLED"

    db.commit()
    db.refresh(registration)

    return {
        "message": "Registration cancelled successfully",
        "data": registration
    }