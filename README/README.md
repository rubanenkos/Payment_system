# Платіжна система - Практична реалізація

Повна реалізація модулів платіжної системи для роботи з платіжним API.

## 🧪 Mock режим - Тестування без реєстрації!

**Не хочете реєструватися в платіжній системі?** Використовуйте Mock режим! 

Проект включає повну імітацію платіжного API для тестування без реєстрації. Дивіться [QUICK_START.md](QUICK_START.md) для швидкого старту або [MOCK_MODE.md](MOCK_MODE.md) для детальної інформації.

## 📋 Структура проекту

```
Payment_system/
├── app.py                 # Backend API (Flask)
├── mock_payment_server.py # Mock платіжний сервер (для тестування без реєстрації)
├── payment_form.html      # HTML-форма для ініціалізації оплати
├── test_signature.py      # Тестовий скрипт для перевірки signature
├── test_callback.py       # Тестовий скрипт для перевірки callback
├── requirements.txt       # Залежності Python
├── config.example.py      # Приклад конфігурації
├── QUICK_START.md         # Швидкий старт з Mock режимом
├── MOCK_MODE.md           # Детальна документація Mock режиму
└── README.md             # Документація
```

## 🚀 Швидкий старт

### 1. Встановлення залежностей

```bash
pip install -r requirements.txt
```

### 2. Налаштування

1. Отримайте `public_key` та `private_key` в особистому кабінеті платіжної системи
2. Відредагуйте `app.py` та встановіть ваші ключі в змінній `CONFIG`:

```python
CONFIG = {
    'PRIVATE_KEY': 'ваш_private_key',
    'PUBLIC_KEY': 'ваш_public_key',
    'RESULT_URL': 'http://localhost:5000/payment/result',
    'SERVER_URL': 'http://localhost:5000/callback'
}
```

### 3. Запуск сервера

```bash
python app.py
```

Сервер запуститься на `http://localhost:5000`

## 📝 Опис компонентів

### Частина 1: Платіжна форма (Фронтенд)

**Файл:** `payment_form.html`

HTML-форма з усіма необхідними полями:
- `public_key` - ідентифікатор магазину
- `amount` - сума платежу
- `currency` - валюта (USD, UAH, EUR, RUB)
- `description` - опис покупки
- `order_id` - номер замовлення
- `result_url` - URL для перенаправлення після оплати
- `server_url` - URL для callback від платіжної системи
- `signature` - криптографічний підпис (генерується автоматично)

**Генерація signature:**
```javascript
signature = base64_encode(sha1(
    private_key + amount + currency + public_key + 
    order_id + type + description + result_url + server_url
))
```

### Частина 2: Callback API (Бекенд)

**Файл:** `app.py`

**Endpoint:** `POST /callback`

Обробляє POST-запити від платіжної системи про статус платежу.

**Перевірка автентичності:**
1. Отримує `data` (base64-encoded JSON) та `signature` від платіжної системи
2. Декодує дані
3. Генерує власний signature:
```python
signature = base64_encode(sha1(
    private_key + amount + currency + public_key + 
    order_id + type + description + status + 
    transaction_id + sender_phone
))
```
4. Порівнює отриманий signature зі згенерованим
5. Якщо збігаються - обробляє платеж

**Статуси платежів:**
- `success` - платіж успішний
- `failure` - платіж не вдався
- `wait_secure` - платіж очікує додаткової перевірки

### Частина 3: API Endpoints

#### `GET /`
Головна сторінка з платіжною формою

#### `POST /api/generate-signature`
Генерація signature для платіжної форми (безпечна генерація на сервері)

**Request:**
```json
{
  "public_key": "your_public_key",
  "amount": "100.00",
  "currency": "UAH",
  "description": "Опис покупки",
  "order_id": "ORDER_123",
  "type": "buy",
  "result_url": "http://localhost:5000/payment/result",
  "server_url": "http://localhost:5000/callback"
}
```

**Response:**
```json
{
  "signature": "generated_signature_here",
  "success": true
}
```

#### `POST /callback`
Callback endpoint для отримання повідомлень від платіжної системи

#### `GET /payment/result`
Сторінка результату платежу (result_url)

#### `GET /api/transactions`
Перегляд логів всіх оброблених транзакцій

#### `GET /test`
Тестова сторінка з документацією API

## 🧪 Тестування

### 1. Тест генерації signature

```bash
python test_signature.py
```

### 2. Тестування платіжної форми

1. Відкрийте `http://localhost:5000/`
2. Заповніть форму тестовими даними
3. Перевірте, що signature генерується коректно

### 3. Тестування callback

**Важливо:** Для тестування callback потрібен публічний URL!

Використайте ngrok:
```bash
ngrok http 5000
```

Потім встановіть `SERVER_URL` на отриманий ngrok URL.

**Тестовий POST-запит:**
```bash
curl -X POST http://localhost:5000/callback \
  -d "data=base64_encoded_data" \
  -d "signature=test_signature"
```

### 4. Перевірка транзакцій

```bash
curl http://localhost:5000/api/transactions
```

## 🔒 Безпека

1. **Ніколи не зберігайте private_key у клієнтському коді!**
   - Генерація signature має відбуватися на сервері
   - У `payment_form.html` використовується `/api/generate-signature`

2. **Завжди перевіряйте signature у callback!**
   - Це запобігає підробці повідомлень

3. **Використовуйте HTTPS у продакшні!**
   - Захищає дані під час передачі

4. **Валідуйте всі вхідні дані!**
   - Перевіряйте формат, типи, діапазони значень

## 📊 Логування

Всі транзакції логуються у змінну `transactions_log` у `app.py`.

У продакшні використовуйте базу даних для зберігання:
- Статусів платежів
- Transaction ID
- Order ID
- Сум та валют
- Timestamp

## 🐛 Відомі обмеження

1. **Логування в пам'яті:** Транзакції зберігаються тільки в пам'яті. При перезапуску сервера дані втрачаються. У продакшні використовуйте БД.

2. **Локальний тест callback:** Для тестування callback потрібен публічний URL (використайте ngrok).

3. **Тестовий режим:** Переконайтеся, що використовуєте тестові ключі платіжної системи для тестування.

## 📚 Додаткові ресурси

- [Документація платіжного API](https://payment-api.example.com/documentation)
- [Flask Documentation](https://flask.palletsprojects.com/)

## ✅ Чеклист для продакшну

- [ ] Налаштувати змінні оточення для ключів
- [ ] Додати базу даних для зберігання транзакцій
- [ ] Налаштувати HTTPS
- [ ] Додати rate limiting для API
- [ ] Налаштувати моніторинг та алерти
- [ ] Додати обробку помилок та retry логіку
- [ ] Налаштувати backup бази даних
- [ ] Додати unit-тести
- [ ] Налаштувати CI/CD

## 📞 Підтримка

При виникненні проблем перевірте:
1. Правильність ключів у конфігурації
2. Доступність callback URL з інтернету
3. Логи сервера на наявність помилок
4. Формат даних у запитах

---

**Розроблено для практичної реалізації модулів платіжної системи**

