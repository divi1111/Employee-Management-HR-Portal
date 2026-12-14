from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from werkzeug.security import generate_password_hash
from ..database import get_db
from ..models import User, Employee
from ..schemas import EmployeeCreate, EmployeeUpdate, EmployeeOut
from ..auth import current_user, require_admin

router = APIRouter(prefix="/api/employees", tags=["Employees"])

@router.post("", response_model=EmployeeOut, status_code=201)
def create_employee(payload: EmployeeCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    if db.query(User).filter((User.username == payload.username) | (User.email == payload.email)).first():
        raise HTTPException(409, "Username or user email already exists")
    if db.query(Employee).filter(Employee.email == payload.email).first():
        raise HTTPException(409, "Employee email already exists")
    user = User(username=payload.username, email=payload.email,
                hashed_password=generate_password_hash(payload.password), role="employee")
    db.add(user)
    db.flush()
    employee = Employee(full_name=payload.full_name, email=payload.email, phone=payload.phone,
        department=payload.department, job_title=payload.job_title,
        joining_date=payload.joining_date, user_id=user.id)
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee

@router.get("", response_model=list[EmployeeOut])
def list_employees(search: str = Query(default="", max_length=120),
                   db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return db.query(Employee).filter(Employee.full_name.ilike(f"%{search}%")).order_by(Employee.full_name).all()

@router.get("/me/profile", response_model=EmployeeOut)
def my_profile(db: Session = Depends(get_db), user: User = Depends(current_user)):
    employee = db.query(Employee).filter(Employee.user_id == user.id).first()
    if not employee:
        raise HTTPException(404, "Employee profile not found")
    return employee

@router.get("/{employee_id}", response_model=EmployeeOut)
def get_employee(employee_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    employee = db.get(Employee, employee_id)
    if not employee:
        raise HTTPException(404, "Employee not found")
    if user.role != "admin" and employee.user_id != user.id:
        raise HTTPException(403, "You can only view your own profile")
    return employee

@router.put("/{employee_id}", response_model=EmployeeOut)
def update_employee(employee_id: int, payload: EmployeeUpdate,
                    db: Session = Depends(get_db), _: User = Depends(require_admin)):
    employee = db.get(Employee, employee_id)
    if not employee:
        raise HTTPException(404, "Employee not found")
    duplicate = db.query(Employee).filter(Employee.email == payload.email, Employee.id != employee_id).first()
    if duplicate:
        raise HTTPException(409, "Email already belongs to another employee")
    employee.full_name = payload.full_name
    employee.email = payload.email
    employee.phone = payload.phone
    employee.department = payload.department
    employee.job_title = payload.job_title
    employee.joining_date = payload.joining_date
    if employee.user:
        employee.user.email = payload.email
    db.commit()
    db.refresh(employee)
    return employee

@router.delete("/{employee_id}")
def delete_employee(employee_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    employee = db.get(Employee, employee_id)
    if not employee:
        raise HTTPException(404, "Employee not found")
    if employee.user:
        db.delete(employee.user)
    db.delete(employee)
    db.commit()
    return {"message": "Employee deleted"}
