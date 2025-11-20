# Інструкція з фінального запуску MVP (RackStack CRM)

## Вступ

Цей документ містить фінальні інструкції для запуску MVP RackStack CRM (FastAPI + React) після успішного проходження всіх інтеграційних тестів.

---

## ЕТАП 1: ФІНАЛЬНА ПІДГОТОВКА СЕРЕДОВИЩА

### 1.1 Переконайтеся, що ви активували віртуальне середовище Python і знаходитесь у корені проекту

**Активація Python VENV:**

```bash
# Windows PowerShell
.\venv\Scripts\Activate.ps1

# Windows CMD
venv\Scripts\activate.bat

# Linux/Mac
source venv/bin/activate
```

### 1.2 Перевірка встановлення залежностей Backend

```bash
# Переконайтеся, що всі залежності встановлені
pip install -r requirements.txt
```

### 1.3 Перевірка встановлення JS-залежностей

Переконайтеся, що ви знаходитесь у директорії `frontend/` та всі залежності встановлені:

```bash
cd frontend
npm install
cd ..
```

### 1.4 Налаштування змінних оточення

**Важливо:** Перед запуском необхідно налаштувати змінні оточення для Firebase.

**Windows PowerShell:**
```powershell
$env:__app_id = "your-app-id"
$env:__firebase_config = '{"type": "service_account", "project_id": "...", "private_key_id": "...", "private_key": "...", "client_email": "...", "client_id": "...", "auth_uri": "https://accounts.google.com/o/oauth2/auth", "token_uri": "https://oauth2.googleapis.com/token", "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs", "client_x509_cert_url": "..."}'
```

**Linux/Mac:**
```bash
export __app_id="your-app-id"
export __firebase_config='{"type": "service_account", "project_id": "...", ...}'
```

**Альтернативно:** Створіть файл `.env` в корені проекту (якщо використовується python-dotenv).

### 1.5 Отримання Firebase ID Token для фронтенду

Для автентифікації на фронтенді потрібен Firebase ID Token. Є кілька способів його отримати:

**Спосіб 1: Через Firebase Console (для тестування)**
1. Відкрийте Firebase Console → Authentication
2. Створіть тестового користувача або використайте існуючого
3. Отримайте токен через Firebase Admin SDK або через веб-інтерфейс

**Спосіб 2: Через браузерну консоль (після входу через Firebase Auth)**
```javascript
// У консолі браузера після входу через Firebase Auth
firebase.auth().currentUser.getIdToken().then(token => {
  console.log('ID Token:', token)
  // Скопіюйте токен та вставте його в форму на фронтенді
})
```

**Спосіб 3: Через скрипт (для розробки)**
Створіть тестовий скрипт для отримання токена (потрібна налаштована Firebase Auth).

**Примітка:** Після отримання токена вставте його в форму на фронтенді або збережіть в `localStorage` через консоль браузера:
```javascript
localStorage.setItem('FIREBASE_ID_TOKEN', 'your-token-here')
```

**АЛЬТЕРНАТИВА: Тимчасове вимкнення автентифікації (тільки для розробки)**

Для швидкого тестування без налаштування Firebase можна тимчасово вимкнути перевірку токена:

**Backend:**
```powershell
$env:DISABLE_AUTH = "true"
$env:DEV_USER_ID = "test-user-dev"
$env:__app_id = "test-app-dev"
```

**Frontend:**
Створіть файл `frontend/.env`:
```env
VITE_DISABLE_AUTH=true
VITE_APP_ID=test-app-dev
```

Або через консоль браузера:
```javascript
window.__disable_auth = true
window.__app_id = 'test-app-dev'
location.reload()
```

**⚠️ УВАГА:** Це тільки для розробки! НЕ використовуйте в продакшені!

Детальні інструкції див. у файлі `DISABLE_AUTH.md`.

---

## ЕТАП 2: ЗАПУСК СЕРВІСІВ (БЕКЕНД ТА ФРОНТЕНД)

Вам потрібні **два окремі вікна терміналу**: одне для FastAPI, інше для React.

### 2.1. Вікно 1: Запуск Бекенду (FastAPI)

Цей сервер обробляє аутентифікацію, CRM-CRUD (через Firestore) та логіку розрахунків.

```bash
# Переконайтеся, що змінні оточення (__app_id, __firebase_config) експортовані
uvicorn app.main:app --reload
```

**Очікується:** 
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Доступні endpoints:**
- API документація (Swagger): http://127.0.0.1:8000/docs
- API документація (ReDoc): http://127.0.0.1:8000/redoc
- Health check: http://127.0.0.1:8000/api/v1/health (якщо реалізовано)

### 2.2. Вікно 2: Запуск Фронтенду (React/Vite)

Цей інтерфейс відображає CRM-дашборд і автоматично отримує токен для зв'язку з бекендом.

```bash
cd frontend
npm run dev
```

**Очікується:**
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://127.0.0.1:5173/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

**Примітка:** Якщо порт 5173 зайнятий, Vite автоматично використає наступний доступний порт.

---

## ЕТАП 3: ФУНКЦІОНАЛЬНА ПЕРЕВІРКА MVP

Відкрийте фронтенд у браузері (зазвичай `http://127.0.0.1:5173/`).

### 3.1. Автентифікація

**Якщо ви бачите повідомлення "Немає токена автентифікації":**

1. На сторінці з'явиться форма для введення Firebase ID Token
2. Отримайте токен одним з способів, описаних у розділі 1.5
3. Вставте токен у поле форми та натисніть "Увійти"
4. Після успішної автентифікації токен збережеться в `localStorage` і буде використовуватися автоматично

**Альтернативно:** Встановіть токен через консоль браузера:
```javascript
localStorage.setItem('FIREBASE_ID_TOKEN', 'your-token-here')
location.reload()
```

### 3.2. Тест CRM (CRUD)

#### Створення Клієнта

1. Перейдіть на сторінку "Клієнти" (або відповідний розділ у навігації).
2. Натисніть кнопку "Створити клієнта" або "Додати клієнта".
3. Заповніть форму:
   - Назва компанії
   - Контактна особа (опціонально)
   - Телефон (опціонально)
   - Email (опціонально)
4. Натисніть "Зберегти" або "Створити".

**Перевірка:** Клієнт повинен негайно з'явитися у списку (завдяки інтеграції з Firestore через FastAPI).

#### Створення Проекту

1. Перейдіть на сторінку "Проєкти" (або відповідний розділ).
2. Натисніть кнопку "Створити проєкт" або "Новий проєкт".
3. Заповніть форму:
   - Назва проєкту
   - Виберіть клієнта зі списку (створеного на попередньому кроці)
   - Статус проєкту
4. Натисніть "Зберегти" або "Створити".

**Перевірка:** Проєкт повинен з'явитися у списку з коректними датами створення та оновлення.

### 3.3. Тест Інженерного Модуля (Розрахунок)

#### Відкриття Конфігуратора

1. Відкрийте створений проєкт (натисніть на нього в списку).
2. Перейдіть до секції "Конфігурація Рядів" або "Розрахунок стелажів".

#### Введення Даних

Заповніть форму конфігуратора ряду:

- **Тип ряду (kind):** CI50, PALLET, SHELF
- **Висота рами (upright_height_mm):** наприклад, 3000 мм
- **Глибина (depth_mm):** наприклад, 600 мм
- **Кількість рядів (row_quantity):** наприклад, 1
- **Секції:**
  - Довжина секції (length_mm): наприклад, 1800 мм
  - Кількість (qty): наприклад, 2
  - Кількість рівнів (levels): наприклад, 3
  - Навантаження на полку (shelf_load_kg): наприклад, 500 кг

#### Фінальний Розрахунок

Натисніть кнопку "Розпочати Розрахунок Проєкту" або "Розрахувати Ряд".

**Перевірка:** 
- Фронтенд повинен надіслати POST запит на `/api/v1/rack/calculate/full/`
- Відобразити повну специфікацію, отриману з Python-логіки:
  - Кількість рам
  - Кількість полок
  - Траверси
  - Перемички
  - Площа зберігання
  - Текстовий звіт (summary_text)

---

## ЕТАП 4: КРИТЕРІЇ УСПІХУ (ДЛЯ ПРЕЗЕНТАЦІЇ)

Ви можете продемонструвати такі ключові можливості:

### ✅ Наскрізна Аутентифікація

- Користувач автоматично входить в систему через Firebase Authentication
- Bearer Token автоматично додається до всіх API запитів
- Всі дані відображаються коректно (завдяки інтеграції з Firestore)

### ✅ Управління Даними (CRM)

- **Створення Клієнта:** Можливість створювати, переглядати, редагувати та видаляти клієнтів
- **Створення Проєкту:** Можливість створювати проєкти та прив'язувати їх до клієнтів
- **CRUD операції:** Всі операції працюють через REST API з автоматичною синхронізацією

### ✅ Інженерний Модуль

- **Введення параметрів:** Користувач може вводити параметри конфігурації стелажів
- **Розрахунок:** Система розраховує специфікацію на основі введених параметрів
- **Відображення результатів:** 
  - Текстовий звіт з детальною інформацією
  - Загальні показники (кількість рам, полок, площа тощо)
  - Специфікація матеріалів

---

## API Endpoints (Довідка)

### Клієнти
- `GET /api/v1/clients/` - Список клієнтів
- `GET /api/v1/clients/{id}` - Отримати клієнта
- `POST /api/v1/clients/` - Створити клієнта
- `PUT /api/v1/clients/{id}` - Оновити клієнта
- `DELETE /api/v1/clients/{id}` - Видалити клієнта

### Проєкти
- `GET /api/v1/projects/` - Список проєктів
- `GET /api/v1/projects/{id}` - Отримати проєкт
- `POST /api/v1/projects/` - Створити проєкт
- `PUT /api/v1/projects/{id}` - Оновити проєкт
- `DELETE /api/v1/projects/{id}` - Видалити проєкт

### Розрахунки
- `POST /api/v1/rack/calculate/` - Розрахувати стелажі (базовий)
- `POST /api/v1/rack/calculate/full/` - Розрахувати стелажі (повний з summary)

### Ряди (Row Configs)
- `GET /api/v1/projects/{project_id}/rows/` - Список рядів проєкту
- `POST /api/v1/projects/{project_id}/rows/` - Створити ряд
- `GET /api/v1/projects/{project_id}/rows/{row_id}` - Отримати ряд
- `PUT /api/v1/projects/{project_id}/rows/{row_id}` - Оновити ряд
- `DELETE /api/v1/projects/{project_id}/rows/{row_id}` - Видалити ряд

---

## Усунення проблем

### Backend не запускається

1. **Перевірте змінні оточення:**
   ```bash
   # Windows PowerShell
   echo $env:__app_id
   echo $env:__firebase_config
   
   # Linux/Mac
   echo $__app_id
   echo $__firebase_config
   ```

2. **Перевірте, що всі залежності встановлені:**
   ```bash
   pip list | grep -E "(fastapi|uvicorn|firebase-admin)"
   ```

3. **Перевірте, що Firebase config валідний JSON:**
   ```bash
   python -c "import json; json.loads('$env:__firebase_config')"
   ```

### Frontend не підключається до Backend

1. **Перевірте, що Backend запущений:**
   - Відкрийте http://127.0.0.1:8000/docs у браузері
   - Має відобразитися Swagger UI

2. **Перевірте CORS налаштування:**
   - У `app/main.py` має бути `allow_origins=["*"]`

3. **Перевірте змінну `VITE_API_BASE_URL`:**
   - Створіть `frontend/.env` з `VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1`

### Помилки аутентифікації

1. **Перевірте Firebase проект:**
   - Service Account має необхідні права доступу до Firestore
   - Firebase проект активний

2. **Перевірте Token:**
   - Відкрийте DevTools → Application → Local Storage
   - Перевірте наявність `FIREBASE_ID_TOKEN`

3. **Перевірте Network запити:**
   - Відкрийте DevTools → Network
   - Перевірте, що заголовок `Authorization: Bearer <token>` додається до запитів

### Тести не проходять

```bash
# Запуск тестів
.\venv\Scripts\Activate.ps1
pytest tests/test_client_crud.py tests/test_rack_calc.py -v
```

Якщо тести падають через Firebase, перевірте, що змінна `PYTEST_CURRENT_TEST` встановлюється автоматично pytest.

---

## Швидкий старт (Команди для копіювання)

### Terminal 1 - Backend
```bash
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

### Terminal 2 - Frontend
```bash
cd frontend
npm run dev
```

---

## Підтвердження готовності

✅ **Бекенд готовий** - FastAPI запущений, тести проходять  
✅ **Фронтенд готовий** - React додаток запущений, інтегрований з API  
✅ **Система інтегрована через Bearer Token** - Аутентифікація працює коректно

---

**Готово до презентації MVP!** 🚀
