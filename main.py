
import os
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, EmailStr
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from pwdlib import PasswordHash
from jose import jwt, JWTError

APP_NAME = "GAB-X SPY"
VERSION = "1.0.0"

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    SECRET_KEY = secrets.token_urlsafe(48)

ALGORITHM = "HS256"
TOKEN_EXPIRE_HOURS = 24

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./gabx_spy.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

password_hash = PasswordHash.recommended()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/login")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    telegram_id = Column(String(50), nullable=True)
    role = Column(String(30), default="user")
    created_at = Column(DateTime, default=datetime.utcnow)


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=APP_NAME,
    version=VERSION,
    description="GAB-X GLOBAL Intelligence & Cybersecurity Platform"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TelegramLinkRequest(BaseModel):
    telegram_id: str


def create_token(user):
    expire = datetime.now(timezone.utc) + timedelta(hours=TOKEN_EXPIRE_HOURS)

    payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": expire
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload.get("sub"))
    except (JWTError, TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user


@app.get("/")
def home():
    return {
        "app": APP_NAME,
        "status": "online",
        "version": VERSION,
        "company": "GAB-X GLOBAL Corporation"
    }


@app.get("/health")
def health():
    return {"status": "healthy", "time": datetime.now(timezone.utc).isoformat()}


@app.post("/api/register")
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    if len(data.password) < 8:
        raise HTTPException(400, "Password must be at least 8 characters")

    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(409, "Email already registered")

    user = User(
        email=data.email,
        password=password_hash.hash(data.password)
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "message": "Registration successful",
        "user_id": user.id
    }


@app.post("/api/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()

    if not user or not password_hash.verify(data.password, user.password):
        raise HTTPException(401, "Incorrect email or password")

    return {
        "access_token": create_token(user),
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "role": user.role
        }
    }


@app.get("/api/me")
def profile(user: User = Depends(get_current_user)):
    return {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "telegram_connected": bool(user.telegram_id),
        "created_at": user.created_at.isoformat()
    }


@app.post("/api/telegram/link")
def link_telegram(
    data: TelegramLinkRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not data.telegram_id.isdigit():
        raise HTTPException(400, "Invalid Telegram ID")

    user.telegram_id = data.telegram_id
    db.commit()

    return {"message": "Telegram ID linked"}


@app.get("/api/osint/search")
def osint_search(
    q: str,
    user: User = Depends(get_current_user)
):
    if len(q.strip()) < 3:
        raise HTTPException(400, "Search query too short")

    return {
        "query": q,
        "results": [
            {
                "source": "DuckDuckGo",
                "url": "https://duckduckgo.com/?q=" + q
            },
            {
                "source": "Google",
                "url": "https://www.google.com/search?q=" + q
            }
        ]
    }


@app.get("/api/security/check")
def security_check(
    domain: str,
    user: User = Depends(get_current_user)
):
    import re

    domain = domain.strip().lower()

    if not re.fullmatch(
        r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}",
        domain
    ):
        raise HTTPException(400, "Invalid domain")

    return {
        "domain": domain,
        "status": "submitted",
        "message": "Basic domain check requested. Full audit is not yet enabled."
    }


@app.get("/api/admin/stats")
def admin_stats(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if user.role != "ceo":
        raise HTTPException(403, "CEO access required")

    return {
        "total_users": db.query(User).count(),
        "app": APP_NAME,
        "version": VERSION
    }
