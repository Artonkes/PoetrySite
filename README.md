# PoetrySite

Сайт для публикации и чтения стихов.  
Простая платформа, где авторы могут выкладывать свои произведения, а читатели — находить и читать поэзию.

### Развитие проекта

|Фукнционал|Статус|
- Регистрация / вход 
- Создание, редактирование и удаление своих стихов
- Просмотр всех стихов + страница конкретного произведения
- Личный кабинет автора
- Простой и чистый дизайн

### Технологии
- Backend: Python + Django
- Frontend: Django templates + Bootstrap
- База данных: SQLite (для разработки) / PostgreSQL (рекомендуется для продакшена)

### Быстрый старт

```bash
git clone https://github.com/Artonkes/PoetrySite.git
cd PoetrySite

# виртуальное окружение
python -m venv venv
source venv/bin/activate    # Linux/Mac
venv\Scripts\activate       # Windows

# установка зависимостей
pip install -r requirements.txt

# миграции и создание суперпользователя
python manage.py migrate
python manage.py createsuperuser

# запуск
python manage.py runserver