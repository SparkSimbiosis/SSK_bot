# Архитектура RackStack MVP

## Структура проекта

Проект переведен на трехзвенную архитектуру:

```
rackstack/
├── backend/                    # FastAPI Backend
│   ├── app/
│   │   ├── main.py            # Точка входа FastAPI
│   │   ├── config.py          # Конфигурация приложения
│   │   ├── api/               # API роуты
│   │   │   └── routes/
│   │   │       ├── projects.py      # CRUD проектов
│   │   │       ├── calculations.py  # Расчеты
│   │   │       └── drawings.py      # Генерация чертежей
│   │   ├── models/            # SQLAlchemy модели
│   │   │   ├── user.py
│   │   │   ├── project.py
│   │   │   └── profile.py
│   │   ├── schemas/           # Pydantic схемы
│   │   │   ├── project.py
│   │   │   └── calculation.py
│   │   ├── services/          # Бизнес-логика
│   │   │   ├── rack_calculator.py   # Мигрировано из services/
│   │   │   ├── excel_exporter.py    # Мигрировано из services/
│   │   │   ├── drawing_service.py   # Генерация чертежей (TODO)
│   │   │   └── storage.py           # S3 хранилище
│   │   ├── tasks/             # Celery задачи
│   │   │   └── drawing_tasks.py
│   │   └── db/                # База данных
│   │       ├── base.py
│   │       └── session.py
│   ├── alembic/               # Миграции БД
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/                   # React/Vue.js Frontend (TODO)
│   └── src/
│       ├── components/
│       ├── services/
│       └── store/
│
├── drawing-service/            # Отдельный сервис для чертежей (TODO)
│   └── app/
│       └── generators/
│
└── docker-compose.yml          # Docker Compose конфигурация
```

## Компоненты

### 1. Backend (FastAPI)

**Основные endpoints:**
- `GET /api/v1/projects/` - Список проектов
- `GET /api/v1/projects/{id}` - Получить проект
- `POST /api/v1/projects/` - Создать проект
- `PUT /api/v1/projects/{id}` - Обновить проект
- `DELETE /api/v1/projects/{id}` - Удалить проект
- `GET /api/v1/clients/` - Список клиентов
- `POST /api/v1/clients/` - Создать клиента
- `POST /api/v1/calculations/calculate` - Рассчитать проект
- `POST /api/v1/drawings/projects/{id}/generate-dxf` - Генерировать DXF

**Модели данных:**
- `Client` - Клиенты и контактные данные
- `User` - Пользователи
- `Project` - Проекты стеллажей
- `Profile` - База профилей стеллажей
- `Attachment` - Вложения (файлы)

**Сервисы:**
- `rack_calculator.py` - Расчет спецификации стеллажей (мигрировано)
- `excel_exporter.py` - Экспорт в Excel (мигрировано)
- `drawing_service.py` - Генерация чертежей (TODO: реализовать с ezdxf)
- `storage.py` - Загрузка файлов в S3

### 2. Database (PostgreSQL)

**Таблицы:**
- `users` - Пользователи
- `clients` - Клиенты (связаны с пользователями)
- `projects` - Проекты (rows и calculation_result в JSONB)
- `profiles` - Профили стеллажей
- `attachments` - Вложения файлов

### 3. Queue (Redis + Celery)

Асинхронные задачи:
- Генерация DXF чертежей
- Генерация PDF чертежей
- Генерация PNG изображений

### 4. Storage (S3)

Хранение файлов:
- Excel спецификации
- DXF чертежи
- PDF чертежи
- PNG изображения

## Миграция из Telegram бота

### Что было мигрировано:

1. ✅ `services/rack_calculator.py` → `backend/app/services/rack_calculator.py`
2. ✅ `services/excel_exporter.py` → `backend/app/services/excel_exporter.py`
3. ✅ Логика расчета сохранена и адаптирована для API

### Что нужно доработать:

1. ⏳ Генерация чертежей (DXF, PDF, PNG)
   - Текущий `drawing_generator.py` использует matplotlib
   - Нужно переделать на ezdxf для DXF
   - Добавить генерацию PDF

2. ⏳ Аутентификация
   - JWT токены
   - Регистрация/вход пользователей

3. ⏳ Загрузка профилей в БД
   - Миграция данных из Excel файла `rack_profiles_SSK.xlsx`
   - Заполнение таблицы `profiles`

4. ⏳ Frontend
   - React/Vue.js приложение
   - Dashboard для проектов
   - Форма ввода данных
   - Отображение результатов

5. ⏳ Celery задачи
   - Настройка Celery
   - Реализация асинхронной генерации чертежей

## Следующие шаги

1. **Настройка БД:**
   ```bash
   # Создать базу данных
   createdb rackstack
   
   # Запустить миграции
   cd backend
   alembic upgrade head
   ```

2. **Запуск Backend:**
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

3. **Запуск с Docker:**
   ```bash
   docker-compose up -d
   ```

4. **Тестирование API:**
   - Открыть http://localhost:8000/docs
   - Протестировать endpoints

5. **Загрузка профилей:**
   - Создать скрипт для загрузки данных из Excel
   - Заполнить таблицу `profiles`

## API Flow

1. **Создание проекта:**
   - Frontend → `POST /api/v1/clients/` для регистрации клиента (при необходимости)
   - Frontend → `POST /api/v1/projects/` с массивом рядов → Backend сохраняет в БД (каждый ряд содержит высоту стоек, глубину, секции и количество одинаковых рядов)

2. **Расчет проекта:**
   - Frontend → `POST /api/v1/calculations/calculate` → Backend:
     - Читает проект и все ряды из БД
     - Вызывает `build_row_spec()` из `rack_calculator.py` для каждого ряда
     - Масштабирует спецификации по количеству одинаковых рядов и агрегирует результат
     - Генерирует Excel
     - Сохраняет результаты в БД
     - Возвращает спецификацию

3. **Генерация чертежа:**
   - Frontend → `POST /api/v1/drawings/projects/{id}/generate-dxf`
   - Backend ставит задачу в Celery
   - Celery генерирует DXF
   - Загружает в S3
   - Обновляет проект в БД
   - Frontend получает уведомление (polling/WebSocket)

## Конфигурация

Все настройки в `backend/app/config.py`:
- База данных: `DATABASE_URL`
- S3: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`
- Celery: `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`

Переменные окружения в `.env` файле (скопировать из `env.example`).

