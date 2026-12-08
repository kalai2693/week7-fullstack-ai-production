
import os
from celery import Celery

REDIS_URL = os.getenv(
    "REDIS_URL",
    "redis://localhost:6379/0"
)

celery_app = Celery(
    "week7_worker",
    broker=REDIS_URL,
    backend=REDIS_URL
)


@celery_app.task
def reindex_tenant_documents(tenant_id: int):
    """
    Background task for re-indexing a tenant's documents.
    """
    return {
        "message": "Tenant documents re-indexing completed",
        "tenant_id": tenant_id
    }
