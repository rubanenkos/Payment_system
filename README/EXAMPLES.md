# Приклади використання API

## 🔑 Генерація signature для платежу

### Python

```python
import requests
import json

# Дані платежу
payment_data = {
    "public_key": "your_public_key",
    "amount": "100.00",
    "currency": "UAH",
    "description": "Оплата товару",
    "order_id": "ORDER_12345",
    "type": "buy",
    "result_url": "http://localhost:5000/payment/result",
    "server_url": "http://localhost:5000/callback"
}

# Запит на генерацію signature
response = requests.post(
    'http://localhost:5000/api/generate-signature',
    json=payment_data
)

result = response.json()
print(f"Signature: {result['signature']}")
```

### JavaScript (Fetch API)

```javascript
const paymentData = {
    public_key: "your_public_key",
    amount: "100.00",
    currency: "UAH",
    description: "Оплата товару",
    order_id: "ORDER_12345",
    type: "buy",
    result_url: "http://localhost:5000/payment/result",
    server_url: "http://localhost:5000/callback"
};

fetch('http://localhost:5000/api/generate-signature', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify(paymentData)
})
.then(response => response.json())
.then(data => {
    console.log('Signature:', data.signature);
});
```

### cURL

```bash
curl -X POST http://localhost:5000/api/generate-signature \
  -H "Content-Type: application/json" \
  -d '{
    "public_key": "your_public_key",
    "amount": "100.00",
    "currency": "UAH",
    "description": "Оплата товару",
    "order_id": "ORDER_12345",
    "type": "buy",
    "result_url": "http://localhost:5000/payment/result",
    "server_url": "http://localhost:5000/callback"
  }'
```

## 📥 Симуляція callback від платіжної системи

### Python

```python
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

# Дані callback
callback_data = {
    'public_key': 'your_public_key',
    'amount': '100.00',
    'currency': 'UAH',
    'description': 'Оплата товару',
    'order_id': 'ORDER_12345',
    'type': 'buy',
    'status': 'success',
    'transaction_id': '1234567890',
    'sender_phone': '+380501234567'
}

# Генерація signature
private_key = 'your_private_key'
signature = generate_signature(callback_data, private_key)

# Кодування даних
data_encoded = base64.b64encode(
    json.dumps(callback_data).encode('utf-8')
).decode('utf-8')

# Відправка callback
response = requests.post(
    'http://localhost:5000/callback',
    data={
        'data': data_encoded,
        'signature': signature
    }
)

print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
```

### cURL

```bash
# Спочатку згенеруйте signature та закодуйте дані
# Потім використайте:

curl -X POST http://localhost:5000/callback \
  -d "data=eyJwdWJsaWNfa2V5IjoieW91cl9wdWJsaWNfa2V5IiwiYW1vdW50IjoiMTAwLjAwIiwiY3VycmVuY3kiOiJVQUgiLCJkZXNjcmlwdGlvbiI6IuKEliIsInN0YXR1cyI6InN1Y2Nlc3MifQ==" \
  -d "signature=generated_signature_here"
```

## 📊 Перегляд транзакцій

### Python

```python
import requests

response = requests.get('http://localhost:5000/api/transactions')
transactions = response.json()

print(f"Всього транзакцій: {transactions['count']}")
for tx in transactions['transactions']:
    print(f"Order ID: {tx['order_id']}, Status: {tx['status']}, Amount: {tx['amount']} {tx['currency']}")
```

### cURL

```bash
curl http://localhost:5000/api/transactions | python -m json.tool
```

## 🔄 Повний цикл платежу

### Крок 1: Створення платежу

```python
import requests
import uuid

# Генерація унікального order_id
order_id = f"ORDER_{uuid.uuid4().hex[:12].upper()}"

payment_data = {
    "public_key": "your_public_key",
    "amount": "100.00",
    "currency": "UAH",
    "description": "Оплата товару",
    "order_id": order_id,
    "type": "buy",
    "result_url": "http://localhost:5000/payment/result",
    "server_url": "http://localhost:5000/callback"
}

# Отримання signature
response = requests.post(
    'http://localhost:5000/api/generate-signature',
    json=payment_data
)

signature = response.json()['signature']
payment_data['signature'] = signature

# Тепер можна відправити форму на платіжний API
print(f"Платіж готовий. Order ID: {order_id}")
print(f"Signature: {signature}")
```

### Крок 2: Обробка callback

Callback автоматично обробиться endpoint `/callback` коли платіжна система надішле повідомлення.

### Крок 3: Перевірка статусу

```python
import requests
import time

order_id = "ORDER_12345"

# Чекаємо трохи для обробки callback
time.sleep(2)

# Перевіряємо транзакції
response = requests.get('http://localhost:5000/api/transactions')
transactions = response.json()

# Шукаємо нашу транзакцію
for tx in transactions['transactions']:
    if tx['order_id'] == order_id:
        print(f"Статус: {tx['status']}")
        print(f"Transaction ID: {tx['transaction_id']}")
        break
```

## 🛡️ Безпечна генерація signature на сервері

**Важливо:** Ніколи не генеруйте signature на клієнті з private_key!

### Правильний підхід:

```javascript
// Клієнтський код
async function initPayment(paymentData) {
    // Відправляємо дані на сервер для генерації signature
    const response = await fetch('/api/generate-signature', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(paymentData)
    });
    
    const result = await response.json();
    
    // Додаємо signature до даних
    paymentData.signature = result.signature;
    
    // Тепер відправляємо форму на платіжний API
    submitToPaymentAPI(paymentData);
}
```

### Неправильний підхід (НЕ РОБІТЬ ТАК!):

```javascript
// ❌ НЕПРАВИЛЬНО - private_key на клієнті!
const privateKey = 'your_private_key'; // НЕБЕЗПЕЧНО!
const signature = generateSignature(data, privateKey);
```

## 📝 Приклади для різних мов

### PHP

```php
<?php
// Генерація signature
function generateSignature($data, $privateKey) {
    $signatureString = 
        $privateKey .
        $data['amount'] .
        $data['currency'] .
        $data['public_key'] .
        $data['order_id'] .
        $data['type'] .
        $data['description'] .
        $data['result_url'] .
        $data['server_url'];
    
    return base64_encode(sha1($signatureString, true));
}

// Використання
$data = [
    'public_key' => 'your_public_key',
    'amount' => '100.00',
    'currency' => 'UAH',
    // ...
];

$signature = generateSignature($data, 'your_private_key');
?>
```

### Node.js

```javascript
const crypto = require('crypto');

function generateSignature(data, privateKey) {
    const signatureString = 
        privateKey +
        data.amount +
        data.currency +
        data.public_key +
        data.order_id +
        data.type +
        data.description +
        data.result_url +
        data.server_url;
    
    const sha1 = crypto.createHash('sha1').update(signatureString).digest();
    return Buffer.from(sha1).toString('base64');
}
```

---

**Більше прикладів у документації платіжного API**

