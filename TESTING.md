# Інструкція з тестування платіжної системи

## 📋 Передумови

1. Python 3.7+ встановлено
2. Отримано `public_key` та `private_key` від LiqPay
3. (Опціонально) ngrok для тестування callback

## 🚀 Крок 1: Встановлення та запуск

### Варіант 1: Використання скрипта

```bash
./run.sh
```

### Варіант 2: Вручну

```bash
# Створення віртуального середовища
python3 -m venv venv
source venv/bin/activate  # На Windows: venv\Scripts\activate

# Встановлення залежностей
pip install -r requirements.txt

# Запуск сервера
python app.py
```

Сервер запуститься на `http://localhost:5000`

## 🧪 Крок 2: Тестування генерації signature

```bash
python test_signature.py
```

**Очікуваний результат:**
- Виведення тестових даних
- Генерація signature для платежу
- Генерація signature для callback
- Перевірка валідності

## 💳 Крок 3: Тестування платіжної форми

1. Відкрийте браузер: `http://localhost:5000/`

2. Заповніть форму:
   - **Public Key**: Ваш public_key від LiqPay
   - **Amount**: 100.00
   - **Currency**: UAH
   - **Description**: Тестовий платіж
   - **Order ID**: (заповниться автоматично або введіть вручну)
   - **Result URL**: `http://localhost:5000/payment/result`
   - **Server URL**: `http://localhost:5000/callback` (або ngrok URL)

3. Натисніть "Оплатити"

4. Перевірте:
   - Форма відправляється на `https://www.liqpay.com/api/pay`
   - У консолі браузера немає помилок
   - Signature генерується коректно

## 🔔 Крок 4: Тестування callback endpoint

### Варіант 1: Використання тестового скрипта

**Важливо:** Спочатку налаштуйте ключі у `test_callback.py`:

```python
PRIVATE_KEY = 'ваш_private_key'
PUBLIC_KEY = 'ваш_public_key'
```

Потім запустіть:

```bash
python test_callback.py
```

**Очікуваний результат:**
- Валідний callback прийнято (статус 200)
- Невірний signature відхилено (статус 403)

### Варіант 2: Використання curl

```bash
# Приклад тестового запиту
curl -X POST http://localhost:5000/callback \
  -d "data=eyJwdWJsaWNfa2V5IjoiLi4uIn0=" \
  -d "signature=test_signature"
```

### Варіант 3: Тестування з реальним LiqPay

1. **Налаштуйте ngrok** (для публічного доступу):
   ```bash
   ngrok http 5000
   ```

2. **Скопіюйте ngrok URL** (наприклад: `https://abc123.ngrok.io`)

3. **Оновіть SERVER_URL** у `app.py`:
   ```python
   'SERVER_URL': 'https://abc123.ngrok.io/callback'
   ```

4. **Використайте цей URL** у платіжній формі

5. **Зробіть тестовий платіж** через LiqPay

6. **Перевірте логи** на сервері - має з'явитися callback

## 📊 Крок 5: Перевірка транзакцій

Після обробки callback перевірте логи:

```bash
curl http://localhost:5000/api/transactions
```

Або відкрийте в браузері: `http://localhost:5000/api/transactions`

## ✅ Чеклист тестування

### Частина 1: Платіжна форма
- [ ] Форма відкривається без помилок
- [ ] Всі обов'язкові поля працюють
- [ ] Order ID генерується автоматично
- [ ] Signature генерується через API
- [ ] Форма відправляється на LiqPay

### Частина 2: Callback endpoint
- [ ] Endpoint приймає POST-запити
- [ ] Декодує base64 дані
- [ ] Генерує signature для перевірки
- [ ] Валідний signature приймається (200)
- [ ] Невірний signature відхиляється (403)
- [ ] Транзакції логуються

### Частина 3: Інтеграція
- [ ] Тестовий платіж через LiqPay
- [ ] Callback отримано від LiqPay
- [ ] Signature перевірено успішно
- [ ] Статус платежу оброблено
- [ ] Користувач перенаправлений на result_url

## 🐛 Розв'язання проблем

### Проблема: "Connection refused" при тестуванні callback

**Рішення:** 
- Переконайтеся, що сервер запущено
- Використайте ngrok для публічного доступу
- Перевірте, що SERVER_URL правильний

### Проблема: "Invalid signature"

**Рішення:**
- Перевірте правильність private_key
- Переконайтеся, що порядок полів у формулі signature правильний
- Перевірте, що всі поля присутні (навіть порожні)

### Проблема: "Помилка декодування даних"

**Рішення:**
- Перевірте формат даних від LiqPay
- Переконайтеся, що дані в base64 форматі
- Перевірте кодування (має бути UTF-8)

## 📝 Приклади тестових даних

### Тестовий callback (успішний платіж)

```json
{
  "public_key": "your_public_key",
  "amount": "100.00",
  "currency": "UAH",
  "description": "Тестовий платіж",
  "order_id": "ORDER_123",
  "type": "buy",
  "status": "success",
  "transaction_id": "1234567890",
  "sender_phone": "+380501234567"
}
```

### Тестовий callback (невдалий платіж)

```json
{
  "public_key": "your_public_key",
  "amount": "100.00",
  "currency": "UAH",
  "description": "Тестовий платіж",
  "order_id": "ORDER_123",
  "type": "buy",
  "status": "failure",
  "transaction_id": "1234567890",
  "sender_phone": "+380501234567"
}
```

## 🔍 Додаткові інструменти

### Перегляд логів сервера

Логи виводяться в консоль. Для детальнішого логування додайте:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Тестування з Postman

1. Імпортуйте колекцію з прикладами запитів
2. Налаштуйте змінні середовища
3. Запустіть тести

### Моніторинг транзакцій

Відкрийте в браузері: `http://localhost:5000/api/transactions`

---

**Успішного тестування! 🚀**

