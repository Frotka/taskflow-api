import logging
from datetime import datetime, timezone

from app.worker.celery_app import celery_app

logger = logging.getLogger("taskflow.celery")

@celery_app.task(name="send_task_created_notification")
def send_task_created_notification(task_id: int, title: str, project_id: int, recipient_email: str) -> dict:
    """Фоновая задача: отправка уведомления при создании новой задачи"""
    timestamp = datetime.now(timezone.utc).isoformat()
    message = (
        f"[{timestamp}] Notification sent to {recipient_email}: "
        f"New task #{task_id} ('{title}') created in project #{project_id}."
    )
    logger.info(message)
    return {
        "status": "sent",
        "task_id": task_id,
        "recipient": recipient_email,
        "timestamp": timestamp,
    }
