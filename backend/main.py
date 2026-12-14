from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from .models import User
from .schemas import LoginInput, UserOut
from .auth import authenticate, create_token, current_user
from .routes import employees, leaves, dashboard

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Employee Management & HR Portal API", version="1.0.0",
              description="REST API for a small employee and leave management portal.")
app.include_router(employees.router)
app.include_router(leaves.router)
app.include_router(dashboard.router)

@app.get("/")
def root():
    return {"message": "Employee Management API", "docs": "/docs"}

@app.post("/api/login")
def login(payload: LoginInput, db: Session = Depends(get_db)):
    user = authenticate(payload.username, payload.password, db)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    return {"access_token": create_token(user), "token_type": "bearer"}

@app.get("/api/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user
