from fastapi import FastAPI

app = FastAPI(title='mc-catalog')


@app.get('/health')
def health():
    return {'status': 'ok'}


@app.get('/v1/sports')
def sports():
    return [
        {'slug': 'football', 'name': 'Football'},
        {'slug': 'hockey', 'name': 'Hockey'},
    ]
