#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Тестовий скрипт для перевірки генерації signature
"""

import hashlib
import base64

def generate_signature_payment(data, private_key):
    """Генерація signature для ініціалізації платежу"""
    signature_string = (
        private_key +
        str(data.get('amount', '')) +
        str(data.get('currency', '')) +
        str(data.get('public_key', '')) +
        str(data.get('order_id', '')) +
        str(data.get('type', 'buy')) +
        str(data.get('description', '')) +
        str(data.get('result_url', '')) +
        str(data.get('server_url', ''))
    )
    
    sha1_hash = hashlib.sha1(signature_string.encode('utf-8')).digest()
    signature = base64.b64encode(sha1_hash).decode('utf-8')
    
    return signature


def generate_signature_callback(data, private_key):
    """Генерація signature для перевірки callback"""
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


if __name__ == '__main__':
    print("=" * 60)
    print("Тест генерації signature")
    print("=" * 60)
    
    # Тестові дані
    private_key = 'test_private_key'
    public_key = 'test_public_key'
    
    # Тест 1: Генерація signature для платежу
    print("\n1. Тест генерації signature для платежу:")
    payment_data = {
        'public_key': public_key,
        'amount': '100.00',
        'currency': 'UAH',
        'description': 'Тестовий платіж',
        'order_id': 'ORDER_123',
        'type': 'buy',
        'result_url': 'http://localhost:5000/payment/result',
        'server_url': 'http://localhost:5000/callback'
    }
    
    signature_payment = generate_signature_payment(payment_data, private_key)
    print(f"Дані: {payment_data}")
    print(f"Signature: {signature_payment}")
    
    # Тест 2: Генерація signature для callback
    print("\n2. Тест генерації signature для callback:")
    callback_data = {
        'public_key': public_key,
        'amount': '100.00',
        'currency': 'UAH',
        'description': 'Тестовий платіж',
        'order_id': 'ORDER_123',
        'type': 'buy',
        'status': 'success',
        'transaction_id': '123456789',
        'sender_phone': '+380501234567'
    }
    
    signature_callback = generate_signature_callback(callback_data, private_key)
    print(f"Дані: {callback_data}")
    print(f"Signature: {signature_callback}")
    
    # Тест 3: Перевірка валідності
    print("\n3. Перевірка валідності:")
    calculated = generate_signature_callback(callback_data, private_key)
    received = signature_callback
    
    if calculated == received:
        print("✓ Signature валідний!")
    else:
        print("✗ Signature не валідний!")
        print(f"  Очікується: {calculated}")
        print(f"  Отримано: {received}")
    
    print("\n" + "=" * 60)

