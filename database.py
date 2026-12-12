
import os
from datetime import datetime

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    DateTime,
    Text,
    ForeignKey
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./gabx_spy.db"
)

connect_args = (
    {"check_same_thread": False}
    if DATABASE_URL.startswith("sqlite")
    else {}
)

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    telegram_id = Column(String(50), unique=True, nullable=True)
    role = Column(String(30), default="user")
    created_at = Column(DateTime, default=datetime.utcnow)

    reports = relationship("SecurityReport", back_populates="user")


class SecurityReport(Base):
    __tablename__ = "security_reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    report_type = Column(String(100), nullable=False)
    target = Column(String(255), nullable=False)
    status = Column(String(50), default="pending")
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="reports")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def add_activity(db, user_id, action, details=None):
    record = ActivityLog(
        user_id=user_id,
        action=action,
        details=details
    )

    db.add(record)
    db.commit()

    return record


def create_report(db, user_id, report_type, target, details=None):
    report = SecurityReport(
        user_id=user_id,
        report_type=report_type,
        target=target,
        details=details
    )

    db.add(report)
    db.commit()
    db.refresh(report)

    return report


def get_user_reports(db, user_id):
    return (
        db.query(SecurityReport)
        .filter(SecurityReport.user_id == user_id)
        .order_by(SecurityReport.created_at.desc())
        .all()
    )


def get_total_users(db):
    return db.query(User).count()


def get_recent_activities(db, limit=20):
    return (
        db.query(ActivityLog)
        .order_by(ActivityLog.created_at.desc())
        .limit(limit)
        .all()
    )


def initialize_database():
    init_db()
    print("GAB-X SPY database initialized")


if __name__ == "__main__":
    initialize_database()
