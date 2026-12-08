
import logging
import json
import time
import uuid

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import select, text

from app.database import engine, create_tables, AsyncSessionLocal
from app.models.user import User
from app.models.document import Document
from app.auth.security import hash_password
from app.auth.router import router as auth_router
from app.routers.documents import router as documents_router
from app.routers.users import router as users_router
from app.routers.background import router as background_router


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("week7_api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()

    async with AsyncSessionLocal() as db:
        result = await db.execute(select(User))
        users = result.scalars().all()

        if not users:
            user_a = User(
                username="tenant_a",
                hashed_password=hash_password("password123"),
                role="admin",
                tenant_id=1
            )

            user_b = User(
                username="tenant_b",
                hashed_password=hash_password("password123"),
                role="user",
                tenant_id=2
            )

            db.add_all([user_a, user_b])

            db.add_all([
                Document(
                    title="Tenant A Document 1",
                    content="Tenant A content 1",
                    tenant_id=1
                ),
                Document(
                    title="Tenant A Document 2",
                    content="Tenant A content 2",
                    tenant_id=1
                ),
                Document(
                    title="Tenant A Document 3",
                    content="Tenant A content 3",
                    tenant_id=1
                ),
                Document(
                    title="Tenant B Document 1",
                    content="Tenant B private content",
                    tenant_id=2
                )
            ])

            await db.commit()

    yield

    await engine.dispose()


app = FastAPI(
    title="Week 7 Full Stack AI Production",
    version="1.0.0",
    lifespan=lifespan
)


@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    request_id = request.headers.get(
        "X-Request-ID",
        str(uuid.uuid4())
    )

    start_time = time.time()

    response = await call_next(request)

    duration_ms = round(
        (time.time() - start_time) * 1000,
        2
    )

    log_data = {
        "request_id": request_id,
        "user_id": getattr(request.state, "user_id", None),
        "tenant_id": getattr(request.state, "tenant_id", None),
        "path": request.url.path,
        "status": response.status_code,
        "duration_ms": duration_ms
    }

    logger.info(json.dumps(log_data))
    response.headers["X-Request-ID"] = request_id

    return response


app.include_router(auth_router)
app.include_router(documents_router)
app.include_router(users_router)
app.include_router(background_router)


@app.get("/")
async def home():
    return {"message": "Week 7 API is running"}


@app.get("/health")
async def health():
    db_status = "ok"

    try:
        async with AsyncSessionLocal() as db:
            await db.execute(text("SELECT 1"))
    except Exception:
        db_status = "down"

    llm_status = "ok"

    result = {
        "status": "ok" if db_status == "ok" and llm_status == "ok" else "down",
        "db": db_status,
        "llm": llm_status
    }

    status_code = 200 if result["status"] == "ok" else 503

    return JSONResponse(
        status_code=status_code,
        content=result
    )
