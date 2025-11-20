<!-- d75d2c6e-e37f-4a63-98f2-31510870e64a 1f889029-9a28-4b5e-afad-aea8665c2543 -->
# Фінальний аудит, тестування та підготовка MVP до запуску

## ЧАСТЬ 1: Виконання тестів і аудит бекенду

### 1.1 Виконання Smoke Test

- Запустити `pytest tests/test_client_crud.py` та `pytest tests/test_rack_calc.py`
- Якщо тести провалюються, виправити логічні помилки в:
- `app/services/firestore.py`
- `app/services/rack_calculator.py`

### 1.2 Аудит залежностей

- Перевірити `requirements.txt` на наявність всіх необхідних залежностей:
- `firebase-admin==6.4.0`
- `fastapi==0.104.1`
- `uvicorn[standard]==0.24.0`
- `httpx==0.25.2` (для тестів)
- `pytest==7.4.4`
- Додати відсутні залежності, якщо потрібно

### 1.3 Фінальна перевірка CORS

- Перевірити `app/main.py`: CORSMiddleware має бути налаштований з `allow_origins=["*"]`
- Переконатися, що middleware дозволяє всі методи та заголовки

## ЧАСТЬ 2: Очищення конфліктного коду (Legacy JS)

### 2.1 Аналіз legacy файлів

- Перевірити наявність файлів: `calculator_pallet.js`, `calculator_shelf.js`, `forms.js`, `sokoban_ssk.js`
- Якщо файли знайдені та не використовуються React-фронтендом:
- Створити директорію `archive/legacy_js/` (якщо не існує)
- Перемістити файли туди або видалити їх
- Перевірити `frontend/index.html` на наявність посилань на legacy JS файли

## ЧАСТЬ 3: Фінальна інтеграція фронтенду та запуск

### 3.1 Перевірка роутингу фронтенду

- Перевірити `frontend/src/services/api.js`:
- Автоматичне прикріплення Bearer Token через interceptor
- Коректні шляхи API: `/clients/`, `/projects/`, `/rack/calculate/`
- Перевірити React компоненти на використання `api.js` сервісу

### 3.2 Налаштування запуску

- Створити/оновити `README.md` або `LAUNCH.md` з інструкціями:
- Команда для запуску FastAPI: `uvicorn app.main:app --reload`
- Команда для запуску Frontend: `cd frontend && npm run dev`
- Змінні оточення: `__app_id`, `__firebase_config`

## Контрольний зріз (MVP Launch Checklist)

Після виконання всіх кроків:

- ✅ Тести проходять успішно
- ✅ Всі залежності встановлені
- ✅ CORS налаштований правильно
- ✅ Legacy JS файли видалені/архівовані
- ✅ Фронтенд інтегрований через Bearer Token
- ✅ Інструкції для запуску готові

**Команди для запуску:**

- Backend: `uvicorn app.main:app --reload`
- Frontend: `cd frontend && npm run dev`

**Підтвердження:** "Бекенд готовий. Фронтенд готовий. Система інтегрована через Bearer Token."

### To-dos

- [ ] Запустити pytest tests/test_client_crud.py та tests/test_rack_calc.py, виправити помилки якщо є
- [ ] Перевірити requirements.txt на наявність всіх залежностей (firebase-admin, fastapi, uvicorn, httpx, pytest)
- [ ] Перевірити налаштування CORSMiddleware в app/main.py (allow_origins=["*"])
- [ ] Перевірити наявність legacy JS файлів (calculator_pallet.js, forms.js, etc.) та архівувати/видалити їх
- [ ] Перевірити frontend/src/services/api.js на коректне використання Bearer Token та API шляхів
- [ ] Створити/оновити інструкції для запуску MVP з командами для backend та frontend