import uvicorn
from fastapi import FastAPI

from app.api.v1.APIPoetry import router as PoetryRouter
from app.api.v1.APIUsers import router as UsersRouter

app = FastAPI()

app.include_router(UsersRouter)
app.include_router(PoetryRouter)

if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)