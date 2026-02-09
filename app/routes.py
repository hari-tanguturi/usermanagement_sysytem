from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .database import SessionLocal
from . import models, schemas, security
from fastapi.security import OAuth2PasswordBearer
import jwt

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
        user_id: int = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

# Register
@router.post("/register", response_model=schemas.UserResponse, status_code=201)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # Validate duplicates
    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(status_code=409, detail="Email already registered")
    if db.query(models.User).filter(models.User.mobile_number == user.mobile_number).first():
         raise HTTPException(status_code=409, detail="Mobile number already registered")
    
    # Name Handling
    full_name = f"{user.first_name.strip()} {user.last_name.strip()}"
    
    # Save
    new_user = models.User(
        full_name=full_name,
        email=user.email,
        mobile_number=user.mobile_number,
        password=user.password, # Plain text as per requirements
        role=user.role,
        status="INACTIVE" # Default
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

# Login
@router.post("/login")
def login(user_credentials: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.mobile_number == user_credentials.mobile_number).first()
    
    if not user or user.password != user_credentials.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if user.status != "ACTIVE":
        raise HTTPException(status_code=401, detail="User is inactive")
    
    access_token = security.create_access_token(data={"user_id": user.id, "role": user.role})
    return {"access_token": access_token, "token_type": "bearer"}

# Activate (Admin only)
@router.put("/activate/{user_id}")
def activate_user(user_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    if current_user.role != "ADMIN":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.status = "ACTIVE"
    db.commit()
    return {"message": "User activated"}

# Deactivate (Soft Delete)
@router.put("/deactivate/{user_id}", summary="Soft Delete / Deactivate User")
def deactivate_user(user_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    if current_user.role != "ADMIN":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.status = "INACTIVE"
    db.commit()
    return {"message": "User deactivated"}

# Me
@router.get("/me", response_model=schemas.UserResponse)
def read_users_me(current_user: models.User = Depends(get_current_user)):
    return current_user

# All Users (Admin only)
@router.get("/users", response_model=list[schemas.UserResponse])
def read_all_users(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    if current_user.role != "ADMIN":
        raise HTTPException(status_code=403, detail="Not authorized")
    return db.query(models.User).all()
