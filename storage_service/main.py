import logging

import uvicorn
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from storage_service.api.routes import build_router
from storage_service.config import Settings
from storage_service.domain.service import ItemService
from storage_service.storage.postgres import PostgresRepository

settings = Settings()
logging.basicConfig(level=settings.log_level)
repository = PostgresRepository(settings.database_url)
repository.init()
app = FastAPI(title="Storage")
app.include_router(build_router(ItemService(repository), repository.healthy))


@app.exception_handler(RequestValidationError)
def validation_error(_: object, __: RequestValidationError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": "invalid request"})


def main() -> None:
    uvicorn.run(app, host=settings.storage_host, port=settings.storage_port, log_level=settings.log_level.lower())


if __name__ == "__main__":
    main()
