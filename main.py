import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

LOG_FILE = Path("logs/app.log")
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("app")

app = FastAPI()


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    logger.error(
        "HTTP error on %s %s: status=%s detail=%s",
        request.method,
        request.url.path,
        exc.status_code,
        exc.detail,
    )
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


@app.exception_handler(Exception)
async def unhandled_exception_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    logger.error(
        "Unhandled error on %s %s: %s: %s",
        request.method,
        request.url.path,
        type(exc).__name__,
        exc,
    )
    return JSONResponse(status_code=500, content={"error": "Internal Server Error"})


@app.get("/")
def read_root() -> dict[str, str]:
    logger.info("GET / called")
    return {"status": "ok", "message": "Hello from FastAPI"}


@app.get("/error/http")
def error_http() -> None:
    raise HTTPException(status_code=400, detail="Bad request demo error")


@app.get("/error/runtime")
def error_runtime() -> None:
    raise RuntimeError("Runtime demo error")


@app.get("/error/zero-division")
def error_zero_division() -> None:
    _ = 1 / 0
