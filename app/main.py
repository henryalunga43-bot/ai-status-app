from fastapi import FastAPI
from prometheus_client import Counter, make_asgi_app

app = FastAPI(title="AI Status App")
app.mount("/metrics", make_asgi_app())

REQUESTS = Counter("app_requests_total", "Requests handled by the app", ["path"])


@app.get("/health")
def health() -> dict[str, str]:
    REQUESTS.labels(path="/health").inc()
    return {"status": "ok"}


@app.get("/")
def home() -> dict[str, str]:
    REQUESTS.labels(path="/").inc()
    return {"message": "Hello from my DevOps project"}


@app.get("/version")
def version() -> dict[str, str]:
    REQUESTS.labels(path="/version").inc()
    return {"version": "0.1.0"}
