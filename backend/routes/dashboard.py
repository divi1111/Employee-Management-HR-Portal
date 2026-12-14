from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, Employee, LeaveRequest
from ..auth import current_user

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("")
def dashboard(db: Session = Depends(get_db), user: User = Depends(current_user)):
    if user.role == "admin":
        return {
            "role": "admin",
            "employee_count": db.query(Employee).count(),
            "pending_leaves": db.query(LeaveRequest).filter(LeaveRequest.status == "pending").count(),
            "leave_count": db.query(LeaveRequest).count()
        }
    employee = db.query(Employee).filter(Employee.user_id == user.id).first()
    leaves = db.query(LeaveRequest).filter(LeaveRequest.employee_id == employee.id).count() if employee else 0
    pending = db.query(LeaveRequest).filter(LeaveRequest.employee_id == employee.id,
        LeaveRequest.status == "pending").count() if employee else 0
    return {"role": "employee", "leave_count": leaves, "pending_leaves": pending}
