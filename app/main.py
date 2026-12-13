from fastapi import FastAPI

from app.api import sports

app = FastAPI(title='mc-catalog')


@app.get('/health')
def health():
    return {'status': 'ok'}


app.include_router(sports.router, prefix='/v1')
