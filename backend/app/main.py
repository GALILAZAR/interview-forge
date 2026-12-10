import logging
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from app.core.config import get_settings
from app.routes import auth, history, interview, resume

log = logging.getLogger(__name__)
app = FastAPI(title="InterviewForge API", version="1.0.0", description="AI-powered mock interview platform.")
allowed_origins = [
    origin.strip()
    for origin in get_settings().client_url.split(",")
    if origin.strip()
]
app.add_middleware(CORSMiddleware, allow_origins=allowed_origins,
                   allow_credentials=False, allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
                   allow_headers=["Authorization", "Content-Type"])


@app.exception_handler(HTTPException)
async def handle_http(request: Request, exc: HTTPException):
    return JSONResponse({"success": False, "message": exc.detail}, status_code=exc.status_code, headers=exc.headers)


@app.exception_handler(RequestValidationError)
async def handle_validation(request: Request, exc: RequestValidationError):
    error = exc.errors()[0]
    field = ".".join(str(x) for x in error["loc"][1:])
    return JSONResponse({"success": False, "message": f"{field}: {error['msg']}"}, status_code=422)


@app.exception_handler(Exception)
async def handle_error(request: Request, exc: Exception):
    log.exception("Unhandled server error")
    return JSONResponse({"success": False, "message": "Something went wrong. Please try again."}, status_code=500)


@app.get("/api/health", tags=["Health"])
def health():
    return {"success": True, "data": {"status": "ok", "service": "InterviewForge"}}


for router in (auth.router, resume.router, interview.router, history.router):
    app.include_router(router, prefix="/api")
