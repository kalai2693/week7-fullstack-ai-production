
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text

from app.database import get_db
from app.models.document import Document
from app.models.user import User
from app.auth.dependencies import get_current_user, require_admin

router = APIRouter()


@router.get("/documents")
async def get_documents(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    await db.execute(
        text("SELECT set_config('app.tenant_id', :tenant_id, true)"),
        {"tenant_id": str(current_user.tenant_id)}
    )

    result = await db.execute(
        select(Document).where(
            Document.tenant_id == current_user.tenant_id
        )
    )

    documents = result.scalars().all()

    return [
        {
            "id": doc.id,
            "title": doc.title,
            "content": doc.content,
            "tenant_id": doc.tenant_id
        }
        for doc in documents
    ]


@router.get("/documents/{document_id}")
async def get_document(
    document_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    await db.execute(
        text("SELECT set_config('app.tenant_id', :tenant_id, true)"),
        {"tenant_id": str(current_user.tenant_id)}
    )

    result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.tenant_id == current_user.tenant_id
        )
    )

    document = result.scalar_one_or_none()

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {
        "id": document.id,
        "title": document.title,
        "content": document.content,
        "tenant_id": document.tenant_id
    }


@router.get("/admin-only")
async def admin_only(
    current_user: User = Depends(require_admin)
):
    return {
        "message": "Welcome, admin!",
        "username": current_user.username,
        "role": current_user.role
    }
