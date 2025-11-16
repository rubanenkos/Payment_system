#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Скрипт для тестування callback endpoint
Імітує запит від платіжної системи
"""

import requests
import json
import base64
import hashlib

def generate_signature_callback(data, private_key):
    """Генерація signature для callback (така ж як у app.py)"""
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
    signature = base64.b64encode(sha1_hash).decode('utf-8')
    
    return signature


def test_callback(base_url='http://localhost:5000', private_key='test_private_key', public_key='test_public_key'):
    """
    Тестування callback endpoint
    
    Args:
        base_url: Базовий URL сервера
        private_key: Приватний ключ для генерації signature
        public_key: Публічний ключ
    """
    print("=" * 60)
    print("Тест callback endpoint")
    print("=" * 60)
    
    # Тестові дані callback від платіжної системи
    callback_data = {
        'public_key': public_key,
        'amount': '100.00',
        'currency': 'UAH',
        'description': 'Тестовий платіж',
        'order_id': 'ORDER_TEST_123',
        'type': 'buy',
        'status': 'success',
        'transaction_id': '1234567890',
        'sender_phone': '+380501234567'
    }
    
    # Генеруємо signature
    signature = generate_signature_callback(callback_data, private_key)
    
    # Кодуємо дані в base64 (як платіжна система)
    data_encoded = base64.b64encode(json.dumps(callback_data).encode('utf-8')).decode('utf-8')
    
    print(f"\nДані callback:")
    print(json.dumps(callback_data, indent=2, ensure_ascii=False))
    print(f"\nEncoded data: {data_encoded}")
    print(f"Signature: {signature}")
    
    # Відправляємо POST-запит
    url = f"{base_url}/callback"
    payload = {
        'data': data_encoded,
        'signature': signature
    }
    
    print(f"\nВідправка запиту на {url}...")
    
    try:
        response = requests.post(url, data=payload)
        
        print(f"\nСтатус відповіді: {response.status_code}")
        print(f"Відповідь: {response.text}")
        
        if response.status_code == 200:
            print("\n✓ Callback оброблено успішно!")
        else:
            print(f"\n✗ Помилка: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("\n✗ Помилка: Не вдалося підключитися до сервера")
        print("Переконайтеся, що сервер запущено: python app.py")
    except Exception as e:
        print(f"\n✗ Помилка: {e}")


def test_invalid_signature(base_url='http://localhost:5000', private_key='test_private_key', public_key='test_public_key'):
    """Тест з невірним signature (має відхилити)"""
    print("\n" + "=" * 60)
    print("Тест з невірним signature (має відхилити)")
    print("=" * 60)
    
    callback_data = {
        'public_key': public_key,
        'amount': '100.00',
        'currency': 'UAH',
        'description': 'Тестовий платіж',
        'order_id': 'ORDER_TEST_123',
        'type': 'buy',
        'status': 'success',
        'transaction_id': '1234567890',
        'sender_phone': '+380501234567'
    }
    
    data_encoded = base64.b64encode(json.dumps(callback_data).encode('utf-8')).decode('utf-8')
    invalid_signature = 'invalid_signature_12345'  # Невірний signature
    
    url = f"{base_url}/callback"
    payload = {
        'data': data_encoded,
        'signature': invalid_signature
    }
    
    print(f"\nВідправка запиту з невірним signature...")
    
    try:
        response = requests.post(url, data=payload)
        
        print(f"Статус відповіді: {response.status_code}")
        print(f"Відповідь: {response.text}")
        
        if response.status_code == 403:
            print("\n✓ Невірний signature правильно відхилено!")
        else:
            print(f"\n⚠ Очікувався статус 403, отримано {response.status_code}")
            
    except Exception as e:
        print(f"\n✗ Помилка: {e}")


if __name__ == '__main__':
    # Налаштування (замініть на ваші реальні ключі для тестування)
    BASE_URL = 'http://localhost:5000'
    PRIVATE_KEY = 'YOUR_PRIVATE_KEY_HERE'  # Замініть на ваш private_key
    PUBLIC_KEY = 'YOUR_PUBLIC_KEY_HERE'    # Замініть на ваш public_key
    
    print("\nВАЖЛИВО: Для тестування з реальними даними платіжної системи")
    print("замініть PRIVATE_KEY та PUBLIC_KEY у цьому скрипті!\n")
    
    # Тест 1: Валідний callback
    test_callback(BASE_URL, PRIVATE_KEY, PUBLIC_KEY)
    
    # Тест 2: Невірний signature
    test_invalid_signature(BASE_URL, PRIVATE_KEY, PUBLIC_KEY)
    
    print("\n" + "=" * 60)
    print("Тестування завершено")
    print("=" * 60)

