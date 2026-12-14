import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from werkzeug.security import generate_password_hash
from backend.database import Base, engine, SessionLocal
from backend.models import User

def main():
    username = input("Admin username: ").strip()
    email = input("Admin email: ").strip()
    password = input("Admin password (minimum 8 characters): ")
    if len(username) < 3 or len(password) < 8 or "@" not in email:
        raise SystemExit("Please enter a username (3+ chars), valid email and password (8+ chars).")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(User).filter((User.username == username) | (User.email == email)).first():
            raise SystemExit("A user with that username or email already exists.")
        db.add(User(username=username, email=email,
                    hashed_password=generate_password_hash(password), role="admin"))
        db.commit()
        print("Admin account created.")
    finally:
        db.close()

if __name__ == "__main__":
    main()
