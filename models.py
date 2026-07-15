from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship

from database import Base

# Student
class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    student_code = Column(String(20), unique=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    status = Column(String(20), nullable=False)

    registrations = relationship(
        "Registration",
        back_populates="student"
    )

# Workshop
class Workshop(Base):
    __tablename__ = "workshops"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    description = Column(String(255))
    maximum_participants = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False)
    start_time = Column(DateTime, nullable=False)

    registrations = relationship(
        "Registration",
        back_populates="workshop"
    )

# Registration
class Registration(Base):
    __tablename__ = "registrations"

    id = Column(Integer, primary_key=True, index=True)

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        nullable=False
    )

    workshop_id = Column(
        Integer,
        ForeignKey("workshops.id"),
        nullable=False
    )

    registered_at = Column(DateTime, nullable=False)

    status = Column(
        String(20),
        nullable=False,
        default="REGISTERED"
    )

    student = relationship(
        "Student",
        back_populates="registrations"
    )

    workshop = relationship(
        "Workshop",
        back_populates="registrations"
    )