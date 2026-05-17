from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import STATIC_DIR
from app.routes import settings_routes


def create_app() -> FastAPI:
    """Собрать приложение FastAPI: сначала API, затем статический фронтенд."""
    app = FastAPI(title="СММ-копирайтер для ВКонтакте")
    app.include_router(settings_routes.router)
    app.mount(
        "/", StaticFiles(directory=STATIC_DIR, html=True), name="static"
    )
    return app


app = create_app()
