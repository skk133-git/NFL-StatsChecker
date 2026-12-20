from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.search import router

app = FastAPI(title="NFL Stat Explorer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.get("/")
def home():
    return {"message": "NFL Stat Explorer API is running"}
