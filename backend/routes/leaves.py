from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from ..database import get_db
from ..models import User, Employee, LeaveRequest
from ..schemas import LeaveCreate, LeaveStatus, LeaveOut
from ..auth import current_user, require_admin

router = APIRouter(prefix="/api/leaves", tags=["Leave requests"])

@router.post("", response_model=LeaveOut, status_code=201)
def create_leave(payload: LeaveCreate, db: Session = Depends(get_db), user: User = Depends(current_user)):
    employee = db.query(Employee).filter(Employee.user_id == user.id).first()
    if not employee:
        raise HTTPException(400, "No employee profile is linked to this account")
    leave = LeaveRequest(employee_id=employee.id, **payload.model_dump())
    db.add(leave)
    db.commit()
    db.refresh(leave)
    return leave

@router.get("", response_model=list[LeaveOut])
def list_leaves(db: Session = Depends(get_db), user: User = Depends(current_user)):
    query = db.query(LeaveRequest).options(joinedload(LeaveRequest.employee))
    if user.role != "admin":
        employee = db.query(Employee).filter(Employee.user_id == user.id).first()
        if not employee:
            return []
        query = query.filter(LeaveRequest.employee_id == employee.id)
    return query.order_by(LeaveRequest.id.desc()).all()

@router.patch("/{leave_id}/status", response_model=LeaveOut)
def update_leave_status(leave_id: int, payload: LeaveStatus, db: Session = Depends(get_db),
                        _: User = Depends(require_admin)):
    leave = db.query(LeaveRequest).options(joinedload(LeaveRequest.employee)).filter(LeaveRequest.id == leave_id).first()
    if not leave:
        raise HTTPException(404, "Leave request not found")
    if leave.status != "pending":
        raise HTTPException(409, "Only pending requests can be reviewed")
    leave.status = payload.status
    db.commit()
    db.refresh(leave)
    return leave
