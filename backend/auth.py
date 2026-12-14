import os
from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from sqlalchemy.orm import Session
from werkzeug.security import check_password_hash
from .database import get_db
from .models import User

SECRET_KEY = os.getenv("SECRET_KEY", "")
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY is missing. Configure it in the .env file.")
serializer = URLSafeTimedSerializer(SECRET_KEY, salt="employee-portal-auth")
bearer = HTTPBearer(auto_error=False)

def create_token(user: User) -> str:
    return serializer.dumps({"user_id": user.id, "role": user.role})

def authenticate(username: str, password: str, db: Session):
    user = db.query(User).filter(User.username == username).first()
    if not user or not check_password_hash(user.hashed_password, password):
        return None
    return user

def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
                 db: Session = Depends(get_db)):
    if credentials is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    try:
        data = serializer.loads(credentials.credentials, max_age=60 * 60 * 8)
    except (BadSignature, SignatureExpired):
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = db.get(User, data.get("user_id"))
    if not user:
        raise HTTPException(status_code=401, detail="User no longer exists")
    return user

def require_admin(user: User = Depends(current_user)):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Administrator access required")
    return user
