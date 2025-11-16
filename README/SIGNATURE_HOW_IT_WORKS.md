# 🔐 Як працює Signature в платіжній системі

## 📋 Що таке Signature?

**Signature (підпис)** - це криптографічний механізм, який забезпечує:
- **Автентичність** - підтверджує, що дані справді прийшли від платіжної системи
- **Цілісність** - гарантує, що дані не були змінені під час передачі
- **Безпеку** - запобігає підробці платежів та шахрайству

Signature генерується на основі всіх важливих даних платежу та секретного ключа, який знає тільки платіжна система та ваш сервер.

---

## 🔄 Два типи Signature

У проекті використовуються **два різні типи signature** для різних етапів:

### 1. Signature для ініціалізації платежу

Використовується при відправці форми на платіжний API.

**Файл:** `app.py` → `generate_signature_payment()`

**Формула:**
```
signature = base64_encode(sha1(
    private_key + 
    amount + 
    currency + 
    public_key + 
    order_id + 
    type + 
    description + 
    result_url + 
    server_url
))
```

**Поля, що входять:**
- `private_key` - ваш секретний ключ (ніколи не передається!)
- `amount` - сума платежу
- `currency` - валюта (UAH, USD, EUR)
- `public_key` - ваш публічний ідентифікатор
- `order_id` - унікальний номер замовлення
- `type` - тип операції (зазвичай "buy")
- `description` - опис покупки
- `result_url` - куди перенаправити після оплати
- `server_url` - куди відправити callback

### 2. Signature для перевірки Callback

Використовується при отриманні повідомлення від платіжної системи про статус платежу.

**Файл:** `app.py` → `generate_signature_callback()`

**Формула:**
```
signature = base64_encode(sha1(
    private_key + 
    amount + 
    currency + 
    public_key + 
    order_id + 
    type + 
    description + 
    status + 
    transaction_id + 
    sender_phone
))
```

**Поля, що входять:**
- Всі поля з першого типу, **плюс:**
- `status` - статус платежу (success, failure, wait_secure)
- `transaction_id` - унікальний ID транзакції від платіжної системи
- `sender_phone` - телефон платника

**Відмінність:** У callback додаються `status`, `transaction_id` та `sender_phone`, але **видаляються** `result_url` та `server_url`.

---

## 🔨 Як генерується Signature

### Крок 1: Формування рядка

Всі поля з'єднуються в один рядок **в строго визначеному порядку**:

```python
signature_string = (
    private_key +
    str(data.get('amount', '')) +
    str(data.get('currency', '')) +
    str(data.get('public_key', '')) +
    # ... інші поля
)
```

**Важливо:** Порядок полів критично важливий! Якщо порядок зміниться, signature буде іншим.

### Крок 2: SHA-1 хешування

Рядок перетворюється в хеш за допомогою алгоритму SHA-1:

```python
sha1_hash = hashlib.sha1(signature_string.encode('utf-8')).digest()
```

SHA-1 створює унікальний "відбиток" рядка:
- Будь-яка зміна даних → змінюється хеш
- Однакові дані → завжди однаковий хеш
- Неможливо відновити оригінальні дані з хешу

### Крок 3: Base64 кодування

Бінарний хеш кодується в текстовий формат Base64:

```python
signature = base64.b64encode(sha1_hash).decode('utf-8')
```

Це потрібно для безпечної передачі через HTTP.

**Результат:** Отримуємо signature - рядок типу `"JeHIB6h6D9P5DizvJEkdCYAnWUE="`

---

## ✅ Як перевіряється Signature

### Процес перевірки Callback

1. **Отримання даних:**
   ```python
   received_data = request.form.get('data')  # base64-encoded JSON
   received_signature = request.form.get('signature')
   ```

2. **Декодування даних:**
   ```python
   decoded_data = base64.b64decode(received_data).decode('utf-8')
   callback_data = json.loads(decoded_data)
   ```

3. **Генерація власного signature:**
   ```python
   calculated_signature = generate_signature_callback(
       callback_data, 
       CONFIG['PRIVATE_KEY']
   )
   ```

4. **Порівняння:**
   ```python
   if received_signature != calculated_signature:
       # Помилка! Дані підроблені або змінені
       return error
   else:
       # Signature валідний - обробляємо платіж
       process_payment()
   ```

### Чому це працює?

- Платіжна система генерує signature з тих самих даних та того самого `private_key`
- Ваш сервер генерує signature з отриманих даних та свого `private_key`
- Якщо `private_key` однаковий → signature збігаються
- Якщо дані змінені → signature не збігаються

---

## 📊 Приклад роботи

### Приклад 1: Генерація signature для платежу

**Вхідні дані:**
```python
data = {
    'public_key': 'test_public_key_67890',
    'amount': '100.00',
    'currency': 'UAH',
    'description': 'Тестовий платіж',
    'order_id': 'ORDER_123',
    'type': 'buy',
    'result_url': 'http://localhost:5000/payment/result',
    'server_url': 'http://localhost:5000/callback'
}
private_key = 'test_private_key_12345'
```

**Крок 1: Формування рядка**
```
"test_private_key_12345" + "100.00" + "UAH" + "test_public_key_67890" + 
"ORDER_123" + "buy" + "Тестовий платіж" + 
"http://localhost:5000/payment/result" + "http://localhost:5000/callback"
```

**Крок 2: SHA-1 хеш**
```
Бінарний хеш: b'\x25\xe1H\x07\xa8z\x0f\xd3\xf9\x0e,\xef$I\x1d\t\x80\'XQ'
```

**Крок 3: Base64**
```
Signature: "JeHIB6h6D9P5DizvJEkdCYAnWUE="
```

### Приклад 2: Перевірка callback

**Отримані дані від платіжної системи:**
```python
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
received_signature = 'lPZ5ACThetecrRbC2FJ+ywcgazk='
```

**Генерація власного signature:**
```python
calculated_signature = generate_signature_callback(
    callback_data, 
    'test_private_key_12345'
)
# Результат: 'lPZ5ACThetecrRbC2FJ+ywcgazk='
```

**Порівняння:**
```python
if received_signature == calculated_signature:
    print("✅ Signature валідний - платіж автентичний!")
else:
    print("❌ Signature не валідний - можлива підробка!")
```

---

## 🔒 Безпека

### Чому signature безпечний?

1. **Секретний ключ не передається:**
   - `private_key` ніколи не відправляється через мережу
   - Знає тільки платіжна система та ваш сервер

2. **Неможливо підробити:**
   - Без знання `private_key` неможливо згенерувати правильний signature
   - Будь-яка зміна даних змінює signature

3. **Односпрямована функція:**
   - З signature неможливо відновити оригінальні дані
   - SHA-1 - це односпрямована хеш-функція

### Що захищає signature?

✅ **Захищає від:**
- Підробки платежів
- Зміни суми платежу
- Зміни статусу платежу
- Підробки callback повідомлень
- Man-in-the-middle атак

❌ **НЕ захищає від:**
- Перехоплення даних (використовуйте HTTPS!)
- Витоку `private_key` (зберігайте в безпеці!)

---

## ⚠️ Важливі моменти

### 1. Порядок полів критично важливий!

```python
# ✅ Правильно
signature_string = private_key + amount + currency + public_key

# ❌ Неправильно - signature буде іншим!
signature_string = amount + private_key + currency + public_key
```

### 2. Порожні поля також входять!

```python
# Якщо order_id порожній, все одно додається порожній рядок
signature_string = private_key + amount + currency + public_key + '' + type
```

### 3. Типи даних мають бути рядками

```python
# ✅ Правильно
str(data.get('amount', ''))

# ❌ Неправильно - може змінити формат
data.get('amount', '')
```

### 4. Private key має бути секретним!

```python
# ❌ НІКОЛИ не робіть так!
private_key = 'my_key'  # В коді
print(private_key)      # В логах
# Передавайте через змінні оточення або config.ini
```

---

## 🔍 Де використовується в проекті

### 1. Генерація для форми (`app.py`)

```python
@app.route('/api/generate-signature', methods=['POST'])
def api_generate_signature():
    data = request.get_json()
    signature = generate_signature_payment(data, CONFIG['PRIVATE_KEY'])
    return jsonify({'signature': signature})
```

**Викликається:** Коли користувач заповнює форму та натискає "Оплатити"

### 2. Перевірка callback (`app.py`)

```python
@app.route('/callback', methods=['POST'])
def callback():
    received_signature = request.form.get('signature')
    calculated_signature = generate_signature_callback(
        callback_data, 
        CONFIG['PRIVATE_KEY']
    )
    if received_signature != calculated_signature:
        return error  # Підробка!
```

**Викликається:** Коли платіжна система надсилає callback про статус платежу

### 3. Mock сервер (`mock_payment_server.py`)

```python
def generate_signature_callback(data, private_key):
    # Така ж логіка, як у реальному API
    signature = base64.b64encode(
        hashlib.sha1(signature_string.encode('utf-8')).digest()
    ).decode('utf-8')
```

**Викликається:** Коли Mock сервер відправляє callback на основний сервер

---

## 🧪 Тестування

### Тестовий скрипт

```bash
python test_signature.py
```

Перевіряє:
- Генерацію signature для платежу
- Генерацію signature для callback
- Валідність signature

### Приклад тесту

```python
# Тест 1: Генерація для платежу
payment_data = {
    'public_key': 'test_public_key',
    'amount': '100.00',
    'currency': 'UAH',
    # ...
}
signature = generate_signature_payment(payment_data, 'test_private_key')
print(f"Signature: {signature}")

# Тест 2: Перевірка валідності
calculated = generate_signature_callback(callback_data, private_key)
received = signature
if calculated == received:
    print("✅ Signature валідний!")
```

---

## 📝 Підсумок

1. **Signature** - це криптографічний підпис, що забезпечує автентичність та цілісність даних

2. **Два типи:**
   - Для ініціалізації платежу (9 полів)
   - Для перевірки callback (10 полів)

3. **Процес генерації:**
   - Формування рядка з полів
   - SHA-1 хешування
   - Base64 кодування

4. **Процес перевірки:**
   - Генерація власного signature
   - Порівняння з отриманим
   - Якщо збігаються → дані валідні

5. **Безпека:**
   - Private key ніколи не передається
   - Неможливо підробити без знання ключа
   - Захищає від підробки та зміни даних

---

**Signature - це основа безпеки платіжної системи! 🔐**

