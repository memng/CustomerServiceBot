from __future__ import annotations

import json
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.staticfiles import StaticFiles
from starlette.websockets import WebSocketState
from fastapi.openapi.utils import get_openapi

from app.core.config import get_settings
from app.core.logging_config import setup_logging
from app.core.security import decode_token
from app.core.database import init_models, shutdown_db
from app.middleware.tenant import TenantMiddleware
from app.middleware.logging import LoggingMiddleware
from app.middleware.rate_limit import RateLimitMiddleware
from app.middleware.auth import AuthMiddleware
from app.core.exceptions import CustomException
from app.api.auth import router as auth_router
from app.api.chat import router as chat_router
from app.api.messages import router as messages_router
from app.api.knowledge import router as knowledge_router
from app.api.agents import router as agents_router
from app.api.tickets import router as tickets_router
from app.api.tenants import router as tenants_router
from app.api.admin import router as admin_router
from app.api.analytics import router as analytics_router
from app.ai.agent import AIAgent
from app.ws.manager import manager


settings = get_settings()
setup_logging(settings)

app = FastAPI(title=settings.app_name, debug=settings.debug)

# CORS (dev-friendly defaults)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middlewares
# - Logging (basic request log)
app.add_middleware(LoggingMiddleware)
# - Tenant (extract X-Tenant-ID header)
app.add_middleware(TenantMiddleware)
# - Rate limit (optional; configured via env)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(AuthMiddleware)


@app.on_event("startup")
async def on_startup() -> None:
    # Ensure base upload directory exists and init DB
    from pathlib import Path

    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    await init_models()
@app.on_event("shutdown")
async def shutdown():
    # 在应用关闭时，确保连接池关闭
    await shutdown_db()


@app.get("/health", tags=["health"])  # simple probe
async def health() -> dict[str, Any]:
    return {"status": "ok"}


@app.exception_handler(CustomException)
async def handle_custom_exception(_request: Request, exc: CustomException):  # type: ignore[no-untyped-def]
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail, "code": exc.error_code})


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=settings.app_name,
        version="1.0.0",
        description="Customer Service Bot API",
        routes=app.routes,
    )
    components = openapi_schema.setdefault("components", {})
    security_schemes = components.setdefault("securitySchemes", {})
    security_schemes["BearerAuth"] = {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT",
    }
    openapi_schema["security"] = [{"BearerAuth": []}]
    # public endpoints without security in spec (configurable)
    def _norm(val):
        if isinstance(val, str):
            return [x.strip() for x in val.split(",") if x.strip()]
        if isinstance(val, list):
            return [str(x).strip() for x in val if str(x).strip()]
        return []

    base_public_paths = {"/health"}
    cfg_public_paths = set(_norm(get_settings().auth_public_paths))
    public_paths = base_public_paths | cfg_public_paths

    api_prefix = settings.api_prefix.rstrip("/")
    default_prefixes = [
        f"{api_prefix}/auth/login",
        f"{api_prefix}/auth/register",
        f"{api_prefix}/auth/tenant/register",
        f"{api_prefix}/auth/tenant/register/send-code",
    ]
    public_prefixes = default_prefixes + _norm(get_settings().auth_public_prefixes)

    paths = openapi_schema.get("paths", {})
    for p, ops in paths.items():
        is_public = p in public_paths or any(p.startswith(pref) for pref in public_prefixes)
        if is_public:
            for _, op in ops.items():
                if isinstance(op, dict):
                    op["security"] = []
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi  # type: ignore[assignment]


# API routes (v1)
app.include_router(auth_router, prefix=settings.api_prefix)
app.include_router(chat_router, prefix=settings.api_prefix)
app.include_router(knowledge_router, prefix=settings.api_prefix)
app.include_router(agents_router, prefix=settings.api_prefix)
app.include_router(tickets_router, prefix=settings.api_prefix)
app.include_router(tenants_router, prefix=settings.api_prefix)
app.include_router(admin_router, prefix=settings.api_prefix)
app.include_router(analytics_router, prefix=settings.api_prefix)
app.include_router(messages_router, prefix=settings.api_prefix)

# Static files for uploaded content (no startup dir check to avoid boot crash)
app.mount("/files", StaticFiles(directory=settings.upload_dir, check_dir=False), name="files")


agent_instance = AIAgent()


@app.websocket("/ws/chat")
async def ws_chat(websocket: WebSocket) -> None:
    # Expect JWT passed via query param `token`. Use its `tid` as the authoritative tenant id.
    token = websocket.query_params.get("token")
    req_tenant = websocket.query_params.get("tenant")

    if not token:
        await websocket.close(code=4401)
        return
    try:
        payload = decode_token(token)
        tid = int(payload.get("tid"))
        uid = int(payload.get("uid"))
    except Exception:
        await websocket.close(code=4401)
        return

    # Optional: if client also provided `tenant`, ensure it matches token.tid
    if req_tenant and str(req_tenant) != str(tid):
        await websocket.close(code=4403)
        return

    await websocket.accept()
    # register connection for targeted notifications
    await manager.connect(uid, websocket)

    try:
        while True:
            # Notifications-only channel: keep the connection alive, optionally handle ping
            try:
                data = await websocket.receive_text()
            except Exception:
                break
            # Minimal heartbeat/ack; do not generate replies here to avoid duplication
            try:
                if data == "ping":
                    await websocket.send_text("pong")
                # else: ignore any other incoming payloads
            except Exception:
                pass
    except WebSocketDisconnect:  # client closed
        if websocket.application_state != WebSocketState.DISCONNECTED:
            await websocket.close()
    finally:
        # cleanup
        try:
            await manager.disconnect(uid, websocket)
        except Exception:
            pass


@app.websocket("/ws/notifications")
async def ws_notifications(websocket: WebSocket) -> None:
    # Simple notification channel stub; accepts and sends heartbeat echoes
    await websocket.accept()
    try:
        while True:
            _ = await websocket.receive_text()
            # respond with a simple heartbeat ack to keep connection alive
            await websocket.send_text("ok")
    except WebSocketDisconnect:
        if websocket.application_state != WebSocketState.DISCONNECTED:
            await websocket.close()


def get_app() -> FastAPI:
    return app
