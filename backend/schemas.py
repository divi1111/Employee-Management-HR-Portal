from datetime import date
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

class LoginInput(BaseModel):
    username: str = Field(min_length=3, max_length=80)
    password: str = Field(min_length=1, max_length=128)

class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: str
    model_config = ConfigDict(from_attributes=True)

class EmployeeCreate(BaseModel):
    username: str = Field(min_length=3, max_length=80)
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str = Field(default="", max_length=30)
    department: str = Field(min_length=2, max_length=80)
    job_title: str = Field(min_length=2, max_length=80)
    joining_date: date

class EmployeeUpdate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str = Field(default="", max_length=30)
    department: str = Field(min_length=2, max_length=80)
    job_title: str = Field(min_length=2, max_length=80)
    joining_date: date

class EmployeeOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    phone: str
    department: str
    job_title: str
    joining_date: date
    user_id: int | None
    model_config = ConfigDict(from_attributes=True)

class LeaveCreate(BaseModel):
    leave_type: str = Field(min_length=2, max_length=40)
    start_date: date
    end_date: date
    reason: str = Field(min_length=5, max_length=1000)

    @model_validator(mode="after")
    def dates_are_valid(self):
        if self.end_date < self.start_date:
            raise ValueError("End date cannot be before start date")
        return self

class LeaveStatus(BaseModel):
    status: str
    @model_validator(mode="after")
    def status_is_valid(self):
        if self.status not in {"approved", "rejected"}:
            raise ValueError("Status must be approved or rejected")
        return self

class LeaveOut(BaseModel):
    id: int
    employee_id: int
    leave_type: str
    start_date: date
    end_date: date
    reason: str
    status: str
    employee: EmployeeOut | None = None
    model_config = ConfigDict(from_attributes=True)
