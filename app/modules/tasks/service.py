import logging

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.modules.projects.service import get_project
from app.modules.tasks.models import Task
from app.modules.tasks.schemas import TaskCreate, TaskUpdate
from app.modules.users.models import User
from app.worker.tasks import send_task_created_notification

logger = logging.getLogger("taskflow.tasks")

def create_task(db: Session, payload: TaskCreate, current_user: User) -> Task:
    get_project(db, payload.project_id, current_user)

    task = Task(
        title=payload.title,
        description=payload.description,
        status=payload.status,
        project_id=payload.project_id,
        assignee_id=current_user.id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    try:
        send_task_created_notification.delay(
            task_id=task.id,
            title=task.title,
            project_id=task.project_id,
            recipient_email=current_user.email,
        )
    except Exception as exc:
        logger.warning("Celery broker unavailable, notification skipped: %s", exc)

    return task

def list_tasks(db: Session, current_user: User, project_id: int | None = None) -> list[Task]:
    query = db.query(Task)
    if project_id is not None:
        get_project(db, project_id, current_user)
        query = query.filter(Task.project_id == project_id)
    elif current_user.role != "admin":
        query = query.filter(Task.assignee_id == current_user.id)
    return query.order_by(Task.id.desc()).all()

def get_task(db: Session, task_id: int, current_user: User) -> Task:
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Задача не найдена")
    if task.assignee_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Нет доступа к этой задаче")
    return task

def update_task(db: Session, task_id: int, payload: TaskUpdate, current_user: User) -> Task:
    task = get_task(db, task_id, current_user)
    if payload.title is not None:
        task.title = payload.title
    if payload.description is not None:
        task.description = payload.description
    if payload.status is not None:
        task.status = payload.status
    db.commit()
    db.refresh(task)
    return task

def delete_task(db: Session, task_id: int, current_user: User) -> None:
    task = get_task(db, task_id, current_user)
    db.delete(task)
    db.commit()
