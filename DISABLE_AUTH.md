# Тимчасове вимкнення перевірки автентифікації

## ⚠️ УВАГА: Тільки для розробки!

Це тимчасове рішення для швидкого тестування без налаштування Firebase Authentication.

## Швидкий старт

**Скрипт `start_mvp.ps1` автоматично встановлює ці змінні!**

Просто запустіть:
```powershell
.\start_mvp.ps1
```

## Ручне налаштування

### Backend

Встановіть змінні оточення:

**Windows PowerShell:**
```powershell
$env:DISABLE_AUTH = "true"
$env:DEV_USER_ID = "test-user-dev"
$env:__app_id = "test-app-dev"
```

**Linux/Mac:**
```bash
export DISABLE_AUTH=true
export DEV_USER_ID=test-user-dev
export __app_id=test-app-dev
```

Після цього запустіть бекенд:
```bash
uvicorn app.main:app --reload
```

### Frontend

**Варіант 1: Через змінну оточення (рекомендовано)**

Створіть файл `frontend/.env`:
```env
VITE_DISABLE_AUTH=true
VITE_APP_ID=test-app-dev
```

**Варіант 2: Через консоль браузера**

Відкрийте консоль браузера (F12) та виконайте:
```javascript
window.__disable_auth = true
window.__app_id = 'test-app-dev'
location.reload()
```

## Що відбувається

- **Backend:** Використовує тестового користувача `test-user-dev` замість перевірки токена
- **Frontend:** Пропускає форму автентифікації та використовує тестового користувача
- **Firestore:** Використовує in-memory storage замість реального Firestore (дані зберігаються тільки під час роботи сервера)

## Повернення автентифікації

1. Видаліть змінну `DISABLE_AUTH` або встановіть її в `false`
2. Видаліть `VITE_DISABLE_AUTH` з `frontend/.env` або встановіть в `false`
3. Перезапустіть обидва сервіси

## Безпека

**НЕ використовуйте це в продакшені!** Це тільки для локальної розробки та тестування.

Дані зберігаються тільки в пам'яті і втрачаються після перезапуску сервера.
