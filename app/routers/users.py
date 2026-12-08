
import logging

from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel, EmailStr

router = APIRouter()
logger = logging.getLogger("week7_api")


class WelcomeEmailRequest(BaseModel):
    email: EmailStr
    username: str


def send_welcome_email(email: str, username: str):
    """
    Background task to send a welcome email.
    Currently logs the email for local testing.
    SMTP integration can be added later.
    """
    logger.info(
        "Welcome email queued for %s (%s)",
        username,
        email
    )


@router.post("/send-welcome-email")
async def welcome_email(
    request: WelcomeEmailRequest,
    background_tasks: BackgroundTasks
):
    background_tasks.add_task(
        send_welcome_email,
        request.email,
        request.username
    )

    return {
        "message": "Welcome email scheduled successfully",
        "email": request.email,
        "username": request.username
    }
