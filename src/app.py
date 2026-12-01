from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from src.routes import router

app = FastAPI()


@app.get('/')
def index() -> str:
    """Endpoint raíz de verificación básica."""
    return 'Hello World'


@app.get('/home')
def render_home() -> FileResponse:
    """Sirve la página estática principal."""
    return FileResponse(
        path=Path(__file__).parent / 'static' / 'index.html'
    )


app.include_router(router)
