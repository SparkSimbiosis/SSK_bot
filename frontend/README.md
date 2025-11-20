# RackStack Frontend

React приложение для системы проектирования стеллажей.

## Технологии

- **React 18** - UI библиотека
- **Vite** - Сборщик и dev-сервер
- **React Router** - Роутинг
- **Zustand** - State management
- **Axios** - HTTP клиент
- **Tailwind CSS** - CSS фреймворк

## Установка

```bash
# Установить зависимости
npm install

# Запустить dev-сервер
npm run dev

# Собрать для продакшена
npm run build

# Предпросмотр продакшен сборки
npm run preview
```

## Структура проекта

```
frontend/
├── src/
│   ├── components/       # React компоненты
│   │   ├── Dashboard/    # Главная страница с проектами
│   │   ├── ProjectForm/  # Форма создания/редактирования проекта
│   │   ├── ResultsView/  # Отображение результатов расчета
│   │   ├── DrawingView/  # Просмотр чертежей
│   │   └── Layout/       # Общий layout приложения
│   ├── services/         # API сервисы
│   │   └── api.js        # API клиент
│   ├── store/            # State management (Zustand)
│   │   └── useProjectStore.js
│   ├── App.jsx           # Главный компонент
│   └── main.jsx          # Точка входа
├── package.json
└── vite.config.js
```

## API

Приложение подключается к Backend API по адресу `http://127.0.0.1:8000/api/v1`

## Разработка

Dev-сервер запускается на `http://localhost:5173` и автоматически проксирует запросы к `/api` на Backend.

