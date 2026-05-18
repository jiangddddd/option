"""FastAPI entrypoint for OptionLab."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import alerts, dashboard, opportunities, options, portfolio, strategy, watchlist

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="OptionLab API",
    description="MVP API for option opportunity monitoring and risk alerts.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard.router)
app.include_router(watchlist.router)
app.include_router(portfolio.router)
app.include_router(opportunities.router)
app.include_router(options.router)
app.include_router(strategy.router)
app.include_router(alerts.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "OptionLab"}
