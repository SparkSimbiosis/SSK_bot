# Як отримати Firebase ID Token для автентифікації

## Спосіб 1: Через форму на фронтенді (найпростіший)

1. Запустіть фронтенд: `cd frontend && npm run dev`
2. Відкрийте браузер на `http://localhost:5173`
3. На сторінці з'явиться форма для введення токена
4. Вставте Firebase ID Token в поле та натисніть "Увійти"

## Спосіб 2: Через консоль браузера

Якщо у вас є доступ до Firebase Auth в браузері:

```javascript
// У консолі браузера (F12)
import { getAuth } from 'firebase/auth'
const auth = getAuth()
// Після входу користувача
auth.currentUser.getIdToken().then(token => {
  console.log('ID Token:', token)
  localStorage.setItem('FIREBASE_ID_TOKEN', token)
  location.reload() // Перезавантажити сторінку
})
```

## Спосіб 3: Через Firebase Admin SDK (Python)

Створіть скрипт для генерації custom token:

```python
import firebase_admin
from firebase_admin import auth, credentials
import json
import os

# Ініціалізуйте Firebase Admin
cred = credentials.Certificate(json.loads(os.environ['__firebase_config']))
firebase_admin.initialize_app(cred)

# Створіть custom token для користувача
uid = "test-user-id"  # або існуючий UID
custom_token = auth.create_custom_token(uid)
print(f"Custom Token: {custom_token.decode('utf-8')}")
```

Потім використайте цей custom token для входу через `signInWithCustomToken` на фронтенді.

## Спосіб 4: Через тестовий скрипт (Node.js)

```javascript
// test-token.js
const admin = require('firebase-admin')
const serviceAccount = require('./path-to-service-account.json')

admin.initializeApp({
  credential: admin.credential.cert(serviceAccount)
})

const uid = 'test-user-id'
admin.auth().createCustomToken(uid)
  .then(customToken => {
    console.log('Custom Token:', customToken)
  })
```

## Важливо

- **ID Token** - це токен, який отримується після входу користувача через Firebase Auth
- **Custom Token** - це токен, який створюється через Admin SDK для входу користувача
- Для MVP можна використати тестовий токен, але для продакшену потрібна повна інтеграція Firebase Authentication

## Для швидкого тестування

Якщо потрібно швидко протестувати без повної налаштування Firebase Auth, можна:

1. Використати тестовий токен з Firebase Console
2. Або тимчасово вимкнути перевірку токена на бекенді (тільки для розробки!)

