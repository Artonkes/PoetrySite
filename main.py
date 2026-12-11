import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.admin import create_admin
from app.api.v1.APIPoetry import router as PoetryRouter
from app.api.v1.APIUsers import router as UsersRouter

app = FastAPI()

create_admin(app)

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(UsersRouter)
app.include_router(PoetryRouter)

if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)
