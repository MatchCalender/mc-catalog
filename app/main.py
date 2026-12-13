from fastapi import FastAPI

from app.api import sports, teams

app = FastAPI(title='mc-catalog')


@app.get('/health')
def health():
    return {'status': 'ok'}


app.include_router(sports.router, prefix='/v1')
app.include_router(teams.router, prefix='/v1')
