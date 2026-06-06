from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.dependencies import require_role
from app import models, schemas
from datetime import datetime

router = APIRouter(prefix="/admin", tags=["管理"])

@router.get("/stats", response_model=schemas.StatsOut)
def get_stats(db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    students = db.query(models.User).filter(models.User.role == "student").count()
    teachers = db.query(models.User).filter(models.User.role == "teacher").count()
    courses = db.query(models.Course).count()
    enrollments = db.query(models.Enrollment).filter(models.Enrollment.status == "enrolled").count()
    today_enroll = db.query(models.Enrollment).filter(models.Enrollment.enrolled_at >= today).count()
    return {
        "student_count": students,
        "teacher_count": teachers,
        "course_count": courses,
        "enrollment_count": enrollments,
        "today_enrollments": today_enroll
    }

def _build_user_out(user: models.User, db: Session) -> dict:
    data = {
        "id": user.id,
        "username": user.username,
        "real_name": user.real_name,
        "student_id": user.student_id,
        "phone": user.phone,
        "email": user.email,
        "role": user.role,
        "is_active": user.is_active,
        "status_updated_at": user.status_updated_at,
        "status_updated_by": user.status_updated_by,
        "status_updated_by_name": None,
        "created_at": user.created_at,
    }
    if user.status_updated_by:
        updater = db.query(models.User).filter(models.User.id == user.status_updated_by).first()
        if updater:
            data["status_updated_by_name"] = updater.real_name or updater.username
    return data

@router.get("/users")
def list_users(role: str = None, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    q = db.query(models.User)
    if role:
        q = q.filter(models.User.role == role)
    users = q.order_by(models.User.id.desc()).all()
    return [_build_user_out(u, db) for u in users]

@router.put("/users/{user_id}/status")
def update_user_status(
    user_id: int,
    data: schemas.UserStatusUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_role("admin"))
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="不能禁用自己的账号")
    user.is_active = data.is_active
    user.status_updated_at = datetime.now()
    user.status_updated_by = current_user.id
    db.commit()
    db.refresh(user)
    return _build_user_out(user, db)
