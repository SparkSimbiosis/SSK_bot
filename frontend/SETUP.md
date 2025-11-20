# Инструкция по установке и запуску Frontend

## Предварительные требования

- Node.js версии 18 или выше
- npm или yarn

## Установка

1. Перейдите в директорию frontend:
```bash
cd frontend
```

2. Установите зависимости:
```bash
npm install
```

## Запуск

Запустите dev-сервер:
```bash
npm run dev
```

Приложение будет доступно по адресу: http://localhost:5173

## Убедитесь, что Backend запущен

Frontend подключается к Backend API по адресу `http://127.0.0.1:8000/api/v1`

Убедитесь, что Backend сервер запущен перед запуском Frontend.

## Структура

- `src/components/` - React компоненты
- `src/services/` - API сервисы
- `src/store/` - State management (Zustand)
- `src/App.jsx` - Главный компонент с роутингом

## Доступные страницы

- `/` - Dashboard (список проектов)
- `/projects/new` - Создание нового проекта
- `/projects/:id` - Редактирование проекта
- `/projects/:id/results` - Результаты расчета
- `/projects/:id/drawing` - Просмотр чертежей

