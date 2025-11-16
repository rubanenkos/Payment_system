# 🧪 Як протестувати функціональність Signature

## 📋 Швидкий старт

### Варіант 1: Використання готового тестового скрипта

Найпростіший спосіб - використати готовий тестовий скрипт:

```bash
python test_signature.py
```

Цей скрипт автоматично:
- ✅ Генерує signature для платежу
- ✅ Генерує signature для callback
- ✅ Перевіряє валідність signature
- ✅ Показує результати

---

## 🔍 Детальне тестування

### Крок 1: Базове тестування генерації

Запустіть тестовий скрипт:

```bash
python test_signature.py
```

**Очікуваний результат:**
```
============================================================
Тест генерації signature
============================================================

1. Тест генерації signature для платежу:
Дані: {...}
Signature: JeHIB6h6D9P5DizvJEkdCYAnWUE=

2. Тест генерації signature для callback:
Дані: {...}
Signature: lPZ5ACThetecrRbC2FJ+ywcgazk=

3. Перевірка валідності:
✓ Signature валідний!
```

---

### Крок 2: Тестування через API

#### 2.1. Запустіть основний сервер

```bash
python app.py
```

Сервер запуститься на `http://localhost:5000`

#### 2.2. Тестування генерації signature через API

**Використання curl:**

```bash
curl -X POST http://localhost:5000/api/generate-signature \
  -H "Content-Type: application/json" \
  -d '{
    "public_key": "test_public_key_67890",
    "amount": "100.00",
    "currency": "UAH",
    "description": "Тестовий платіж",
    "order_id": "ORDER_TEST_123",
    "type": "buy",
    "result_url": "http://localhost:5000/payment/result",
    "server_url": "http://localhost:5000/callback"
  }'
```

**Очікувана відповідь:**
```json
{
  "signature": "JeHIB6h6D9P5DizvJEkdCYAnWUE=",
  "success": true
}
```

**Використання Python:**

```python
import requests

data = {
    "public_key": "test_public_key_67890",
    "amount": "100.00",
    "currency": "UAH",
    "description": "Тестовий платіж",
    "order_id": "ORDER_TEST_123",
    "type": "buy",
    "result_url": "http://localhost:5000/payment/result",
    "server_url": "http://localhost:5000/callback"
}

response = requests.post(
    'http://localhost:5000/api/generate-signature',
    json=data
)

print(response.json())
# {'signature': 'JeHIB6h6D9P5DizvJEkdCYAnWUE=', 'success': True}
```

---

### Крок 3: Тестування перевірки signature (Callback)

#### 3.1. Запустіть обидва сервери

**Термінал 1:**
```bash
python app.py
```

**Термінал 2:**
```bash
python mock_payment_server.py
```

#### 3.2. Використайте готовий тестовий скрипт

```bash
python test_callback.py
```

**Очікуваний результат:**
```
============================================================
Тест callback endpoint
============================================================

Дані callback: {...}
Encoded data: eyJwdWJsaWNfa2V5Ijoi...
Signature: lPZ5ACThetecrRbC2FJ+ywcgazk=

Відправка запиту на http://localhost:5000/callback...

Статус відповіді: 200
Відповідь: {"status":"ok","message":"Callback оброблено успішно"}

✓ Callback оброблено успішно!
```

#### 3.3. Тестування вручну через curl

**Спочатку згенеруйте signature:**

```python
# test_manual_callback.py
import hashlib
import base64
import json

def generate_signature_callback(data, private_key):
    signature_string = (
        private_key +
        str(data.get('amount', '')) +
        str(data.get('currency', '')) +
        str(data.get('public_key', '')) +
        str(data.get('order_id', '')) +
        str(data.get('type', 'buy')) +
        str(data.get('description', '')) +
        str(data.get('status', '')) +
        str(data.get('transaction_id', '')) +
        str(data.get('sender_phone', ''))
    )
    sha1_hash = hashlib.sha1(signature_string.encode('utf-8')).digest()
    return base64.b64encode(sha1_hash).decode('utf-8')

# Дані для тесту
callback_data = {
    'public_key': 'test_public_key_67890',
    'amount': '100.00',
    'currency': 'UAH',
    'description': 'Тестовий платіж',
    'order_id': 'ORDER_123',
    'type': 'buy',
    'status': 'success',
    'transaction_id': 'TXN_1234567890',
    'sender_phone': '+380501234567'
}

private_key = 'test_private_key_12345'

# Генерація signature
signature = generate_signature_callback(callback_data, private_key)

# Кодування даних
data_encoded = base64.b64encode(
    json.dumps(callback_data).encode('utf-8')
).decode('utf-8')

print(f"Data: {data_encoded}")
print(f"Signature: {signature}")
```

**Потім відправте callback:**

```bash
curl -X POST http://localhost:5000/callback \
  -d "data=eyJwdWJsaWNfa2V5IjogInRlc3RfcHVibGljX2tleV82Nzg5MCIsICJhbW91bnQiOiAiMTAwLjAwIiwgImN1cnJlbmN5IjogIlVBSCIsICJkZXNjcmlwdGlvbiI6ICJUZXN0IiwgInN0YXR1cyI6ICJzdWNjZXNzIiwgInRyYW5zYWN0aW9uX2lkIjogIlRYTl8xMjM0NTY3ODkwIn0=" \
  -d "signature=lPZ5ACThetecrRbC2FJ+ywcgazk="
```

---

### Крок 4: Тестування через веб-інтерфейс

#### 4.1. Повний цикл тестування

1. **Запустіть обидва сервери:**
   ```bash
   # Термінал 1
   python app.py
   
   # Термінал 2
   python mock_payment_server.py
   ```

2. **Відкрийте платіжну форму:**
   ```
   http://localhost:5000/
   ```

3. **Заповніть форму:**
   - Amount: 100.00
   - Currency: UAH
   - Description: Тестовий платіж
   - Mock режим: увімкнений (за замовчуванням)

4. **Натисніть "Оплатити"**

5. **На платіжній сторінці натисніть "Успішний платіж"**

6. **Перевірте результати:**
   ```bash
   curl http://localhost:5000/api/transactions
   ```

**Очікуваний результат:**
```json
{
  "count": 1,
  "transactions": [
    {
      "status": "success",
      "order_id": "ORDER_...",
      "transaction_id": "TXN_...",
      "verified": true
    }
  ]
}
```

**Якщо `verified: true`** - signature перевірено успішно! ✅

---

## 🧪 Тестування різних сценаріїв

### Тест 1: Валідний signature

```python
# test_valid_signature.py
import requests
import json
import base64
import hashlib

def generate_signature(data, private_key):
    signature_string = (
        private_key +
        str(data.get('amount', '')) +
        str(data.get('currency', '')) +
        str(data.get('public_key', '')) +
        str(data.get('order_id', '')) +
        str(data.get('type', 'buy')) +
        str(data.get('description', '')) +
        str(data.get('status', '')) +
        str(data.get('transaction_id', '')) +
        str(data.get('sender_phone', ''))
    )
    sha1_hash = hashlib.sha1(signature_string.encode('utf-8')).digest()
    return base64.b64encode(sha1_hash).decode('utf-8')

# Тестові дані
callback_data = {
    'public_key': 'test_public_key_67890',
    'amount': '100.00',
    'currency': 'UAH',
    'description': 'Тест',
    'order_id': 'ORDER_123',
    'type': 'buy',
    'status': 'success',
    'transaction_id': 'TXN_123',
    'sender_phone': '+380501234567'
}

private_key = 'test_private_key_12345'
signature = generate_signature(callback_data, private_key)

# Відправка
data_encoded = base64.b64encode(
    json.dumps(callback_data).encode('utf-8')
).decode('utf-8')

response = requests.post(
    'http://localhost:5000/callback',
    data={'data': data_encoded, 'signature': signature}
)

print(f"Status: {response.status_code}")
print(f"Response: {response.text}")

# Очікується: 200 OK
```

### Тест 2: Невірний signature

```python
# test_invalid_signature.py
import requests
import json
import base64

callback_data = {
    'public_key': 'test_public_key_67890',
    'amount': '100.00',
    'currency': 'UAH',
    'description': 'Тест',
    'order_id': 'ORDER_123',
    'type': 'buy',
    'status': 'success',
    'transaction_id': 'TXN_123',
    'sender_phone': '+380501234567'
}

data_encoded = base64.b64encode(
    json.dumps(callback_data).encode('utf-8')
).decode('utf-8')

# Невірний signature
invalid_signature = 'wrong_signature_12345'

response = requests.post(
    'http://localhost:5000/callback',
    data={'data': data_encoded, 'signature': invalid_signature}
)

print(f"Status: {response.status_code}")
print(f"Response: {response.text}")

# Очікується: 403 Forbidden
```

### Тест 3: Змінені дані

```python
# test_modified_data.py
import requests
import json
import base64
import hashlib

def generate_signature(data, private_key):
    signature_string = (
        private_key +
        str(data.get('amount', '')) +
        str(data.get('currency', '')) +
        str(data.get('public_key', '')) +
        str(data.get('order_id', '')) +
        str(data.get('type', 'buy')) +
        str(data.get('description', '')) +
        str(data.get('status', '')) +
        str(data.get('transaction_id', '')) +
        str(data.get('sender_phone', ''))
    )
    sha1_hash = hashlib.sha1(signature_string.encode('utf-8')).digest()
    return base64.b64encode(sha1_hash).decode('utf-8')

# Оригінальні дані
original_data = {
    'public_key': 'test_public_key_67890',
    'amount': '100.00',
    'currency': 'UAH',
    'description': 'Тест',
    'order_id': 'ORDER_123',
    'type': 'buy',
    'status': 'success',
    'transaction_id': 'TXN_123',
    'sender_phone': '+380501234567'
}

private_key = 'test_private_key_12345'
signature = generate_signature(original_data, private_key)

# Змінюємо дані (наприклад, збільшуємо суму)
modified_data = original_data.copy()
modified_data['amount'] = '1000.00'  # Змінено з 100.00 на 1000.00

data_encoded = base64.b64encode(
    json.dumps(modified_data).encode('utf-8')
).decode('utf-8')

# Відправляємо змінені дані, але старий signature
response = requests.post(
    'http://localhost:5000/callback',
    data={'data': data_encoded, 'signature': signature}
)

print(f"Status: {response.status_code}")
print(f"Response: {response.text}")

# Очікується: 403 Forbidden (signature не збігається!)
```

---

## 📊 Перевірка результатів

### Перегляд логів сервера

Після тестування перевірте логи основного сервера:

```
[2025-11-16 14:36:51,111] INFO in app: Callback отримано!
[2025-11-16 14:36:51,111] INFO in app: Callback: received_signature=lPZ5ACThetecrRbC2FJ+ywcgazk=
[2025-11-16 14:36:51,111] INFO in app: Callback: Успішно оброблено транзакцію TXN_..., статус: success
```

### Перегляд транзакцій

```bash
curl http://localhost:5000/api/transactions
```

Перевірте поле `verified`:
- `"verified": true` - ✅ Signature валідний
- Якщо транзакції немає - ❌ Signature не валідний (транзакція відхилена)

---

## ✅ Чеклист тестування

### Базове тестування
- [ ] Запущено `test_signature.py` - всі тести пройшли
- [ ] Запущено `test_callback.py` - callback прийнято
- [ ] Перевірено транзакції - `verified: true`

### Тестування через API
- [ ] POST `/api/generate-signature` повертає signature
- [ ] POST `/callback` з валідним signature - 200 OK
- [ ] POST `/callback` з невалідним signature - 403 Forbidden

### Тестування через веб-інтерфейс
- [ ] Форма генерує signature
- [ ] Mock платіжна сторінка працює
- [ ] Callback відправляється та обробляється
- [ ] Транзакція з'являється в `/api/transactions`

### Тестування безпеки
- [ ] Невірний signature відхиляється
- [ ] Змінені дані виявляються
- [ ] Порожні поля обробляються правильно
- [ ] Порядок полів важливий

---

## 🐛 Розв'язання проблем

### Проблема: "Signature не валідний"

**Можливі причини:**
1. Неправильний `private_key`
2. Неправильний порядок полів
3. Порожні поля обробляються неправильно
4. Типи даних (рядки vs числа)

**Рішення:**
```python
# Перевірте, що використовуєте правильний ключ
print(f"Private key: {CONFIG['PRIVATE_KEY']}")

# Перевірте порядок полів
print(f"Signature string: {signature_string}")

# Перевірте типи
print(f"Amount type: {type(data.get('amount'))}")
```

### Проблема: "Помилка декодування даних"

**Рішення:**
```python
# Перевірте формат base64
try:
    decoded = base64.b64decode(received_data).decode('utf-8')
    print(f"Decoded: {decoded}")
except Exception as e:
    print(f"Error: {e}")
```

---

## 📝 Приклади тестів

### Приклад 1: Швидкий тест

```bash
# Запустіть сервер
python app.py

# В іншому терміналі
python test_signature.py
python test_callback.py
```

### Приклад 2: Повне тестування

```bash
# Термінал 1
python app.py

# Термінал 2
python mock_payment_server.py

# Термінал 3
python test_signature.py
python test_callback.py

# Перевірка через браузер
# 1. Відкрийте http://localhost:5000/
# 2. Заповніть форму
# 3. Зробіть платіж
# 4. Перевірте http://localhost:5000/api/transactions
```

---

## 🎯 Висновок

Для тестування signature використовуйте:

1. **Швидкий тест:** `python test_signature.py`
2. **Тест callback:** `python test_callback.py`
3. **Повний цикл:** Через веб-інтерфейс
4. **API тести:** Через curl або Python requests

**Головне:** Перевіряйте поле `verified: true` в транзакціях - це означає, що signature валідний! ✅

