import logging

import uvicorn
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from gateway.api.routes import build_router
from gateway.config import Settings
from gateway.domain.service import GatewayService
from gateway.storage.client import StorageClient

settings = Settings()
logging.basicConfig(level=settings.log_level)
app = FastAPI(title="Gateway")
app.include_router(
    build_router(
        GatewayService(StorageClient(settings.storage_url, settings.storage_timeout)),
        settings.diagnostic_token,
    )
)


@app.exception_handler(RequestValidationError)
def validation_error(_: object, __: RequestValidationError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": "invalid request"})


def main() -> None:
    uvicorn.run(app, host=settings.gateway_host, port=settings.gateway_port, log_level=settings.log_level.lower())


if __name__ == "__main__":
    main()
