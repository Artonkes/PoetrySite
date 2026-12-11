import os
from pathlib import Path

from dotenv import load_dotenv

current_dir = Path(__file__).parent
project_root = current_dir.parent

dotenv_path = project_root / ".env"

if dotenv_path.exists():
    load_dotenv(dotenv_path)
else:
    print(f".env is no exist at {dotenv_path}")

# JWT and HASH PASSWORD
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM") or os.getenv("ALGORITM")
KEY_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES") or 15)

# print(f"secret key: {SECRET_KEY} \nalgoritm: {ALGORITM}\n key_minutes: {KEY_EXPIRE_MINUTES}")

# DataBase
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_NAME = os.getenv("DB_NAME")

URL_DATABASE = f"postgresql+asyncpg://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

TEST_DATABASE = f"sqlite+aiosqlite:///{(project_root / 'TEST_DATABASE.db').as_posix()}"
