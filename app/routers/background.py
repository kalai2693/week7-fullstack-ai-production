
from fastapi import APIRouter, Depends
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.celery_worker import reindex_tenant_documents

router = APIRouter()


@router.post("/reindex-documents")
async def reindex_documents(
    current_user: User = Depends(get_current_user)
):
    task = reindex_tenant_documents.delay(
        current_user.tenant_id
    )

    return {
        "message": "Document re-indexing job submitted",
        "task_id": task.id,
        "tenant_id": current_user.tenant_id
    }
