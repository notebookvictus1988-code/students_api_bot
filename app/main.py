import os
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.auth import check_admin, get_current_user
from app.database import Base, engine, get_db
from app.models import Student
from app.schemas import StudentCreate, StudentResponse, StudentUpdate

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Talabalar CRUD API")


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.post("/students", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(
    student_data: StudentCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    check_admin(current_user)

    existing_student = db.query(Student).filter(Student.email == student_data.email).first()
    if existing_student:
        raise HTTPException(status_code=409, detail="Bu email allaqachon mavjud")

    new_student = Student(
        first_name=student_data.first_name,
        last_name=student_data.last_name,
        email=student_data.email,
        birth_date=student_data.birth_date,
        group_name=student_data.group_name,
    )
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student


@app.get("/students", response_model=list[StudentResponse])
def get_students(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    group_name: str | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Student)

    if group_name:
        query = query.filter(Student.group_name == group_name.strip())

    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(
            (Student.first_name.ilike(pattern)) | (Student.last_name.ilike(pattern))
        )

    students = query.order_by(Student.id.asc()).offset(offset).limit(limit).all()
    return students


@app.get("/students/{student_id}", response_model=StudentResponse)
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Talaba topilmadi")
    return student


@app.put("/students/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: int,
    student_data: StudentUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    check_admin(current_user)

    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Talaba topilmadi")

    duplicate_email = (
        db.query(Student)
        .filter(Student.email == student_data.email, Student.id != student_id)
        .first()
    )
    if duplicate_email:
        raise HTTPException(status_code=409, detail="Bu email allaqachon mavjud")

    student.first_name = student_data.first_name
    student.last_name = student_data.last_name
    student.email = student_data.email
    student.birth_date = student_data.birth_date
    student.group_name = student_data.group_name

    db.commit()
    db.refresh(student)
    return student


@app.delete("/students/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    check_admin(current_user)

    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Talaba topilmadi")

    db.delete(student)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)