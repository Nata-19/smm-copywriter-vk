import uvicorn

from app.config import APP_PORT
from app.db import init_db
from app.main import app

if __name__ == "__main__":
    init_db()
    print(f"Приложение запущено. Откройте в браузере: http://localhost:{APP_PORT}")
    uvicorn.run(app, host="127.0.0.1", port=APP_PORT)
