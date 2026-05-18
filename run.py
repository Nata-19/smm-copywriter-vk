import threading
import webbrowser

import uvicorn

from app.config import APP_PORT
from app.db import init_db
from app.main import app

if __name__ == "__main__":
    init_db()
    url = f"http://localhost:{APP_PORT}"
    print(f"Приложение запущено. Откройте в браузере: {url}")
    # Открыть браузер автоматически через 1.5 с — к этому моменту сервер уже поднят.
    threading.Timer(1.5, lambda: webbrowser.open(url)).start()
    uvicorn.run(app, host="127.0.0.1", port=APP_PORT)
