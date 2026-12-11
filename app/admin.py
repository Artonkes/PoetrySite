from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request

from app.config import SECRET_KEY
from app.database import engine
from app.models import PoetryModel, RatingModel, UsersModel
from app.services.auth_servises import get_password_hash

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin"


class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        username = form.get("username")
        password = form.get("password")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            request.session.update({"admin_logged_in": True})
            return True

        return False

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        return bool(request.session.get("admin_logged_in"))


class UsersAdmin(ModelView, model=UsersModel):
    name = "Пользователь"
    name_plural = "Пользователи"
    icon = "fa-solid fa-user"

    column_list = [
        UsersModel.id,
        UsersModel.name,
        UsersModel.create_at,
        UsersModel.update_at,
    ]
    column_searchable_list = [UsersModel.name]
    column_sortable_list = [UsersModel.id, UsersModel.name, UsersModel.create_at]
    column_details_exclude_list = [UsersModel.password]
    form_columns = [UsersModel.name, UsersModel.password]
    column_labels = {
        UsersModel.id: "ID",
        UsersModel.name: "Имя",
        UsersModel.password: "Пароль",
        UsersModel.create_at: "Создан",
        UsersModel.update_at: "Обновлён",
    }
    page_size = 25

    async def on_model_change(
        self, data: dict, model, is_created: bool, request: Request
    ) -> None:
        password = data.get("password")

        if password and not str(password).startswith("$argon2"):
            data["password"] = get_password_hash(str(password))
        elif not is_created and not password:
            data.pop("password", None)


class PoetryAdmin(ModelView, model=PoetryModel):
    name = "Стих"
    name_plural = "Стихи"
    icon = "fa-solid fa-book"

    column_list = [
        PoetryModel.id,
        PoetryModel.name,
        PoetryModel.genre,
        PoetryModel.author_id,
        PoetryModel.create_at,
    ]
    column_searchable_list = [PoetryModel.name, PoetryModel.text, PoetryModel.genre]
    column_sortable_list = [
        PoetryModel.id,
        PoetryModel.name,
        PoetryModel.genre,
        PoetryModel.create_at,
    ]
    column_default_sort = [(PoetryModel.create_at, True)]
    form_columns = [
        PoetryModel.name,
        PoetryModel.genre,
        PoetryModel.text,
        PoetryModel.author,
    ]
    column_labels = {
        PoetryModel.id: "ID",
        PoetryModel.name: "Название",
        PoetryModel.genre: "Жанр",
        PoetryModel.text: "Текст",
        PoetryModel.author_id: "Автор",
        PoetryModel.author: "Автор",
        PoetryModel.create_at: "Создан",
        PoetryModel.update_at: "Обновлён",
    }
    page_size = 25


UsersAdmin.identity = "users"
PoetryAdmin.identity = "poetry"


class RatingAdmin(ModelView, model=RatingModel):
    name = "Оценка"
    name_plural = "Оценки"
    icon = "fa-solid fa-star"

    column_list = [
        RatingModel.id,
        RatingModel.poetry_id,
        RatingModel.user_id,
        RatingModel.value,
        RatingModel.create_at,
    ]
    column_sortable_list = [
        RatingModel.id,
        RatingModel.value,
        RatingModel.create_at,
    ]
    column_default_sort = [(RatingModel.create_at, True)]
    column_labels = {
        RatingModel.id: "ID",
        RatingModel.poetry_id: "Стих",
        RatingModel.user_id: "Пользователь",
        RatingModel.value: "Оценка",
        RatingModel.create_at: "Создана",
        RatingModel.update_at: "Обновлена",
    }
    page_size = 50


RatingAdmin.identity = "ratings"


def create_admin(app) -> Admin:
    admin = Admin(
        app=app,
        engine=engine,
        authentication_backend=AdminAuth(
            secret_key=SECRET_KEY or "poetry-admin-secret"
        ),
        title="Poetry Site — Админ панель",
    )
    admin.add_view(UsersAdmin)
    admin.add_view(PoetryAdmin)
    admin.add_view(RatingAdmin)
    return admin
