#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Платіжна система - Backend API
Обробка платежів через платіжний API
"""

from flask import Flask, request, jsonify, render_template_string
import hashlib
import base64
import json
from datetime import datetime
import os
import configparser

app = Flask(__name__)

# Завантаження конфігурації з config.ini
config = configparser.ConfigParser()
config.read('config.ini')

CONFIG = {
    'PRIVATE_KEY': os.getenv('PAYMENT_PRIVATE_KEY', config.get('payment', 'PRIVATE_KEY', fallback='test_private_key_12345')),
    'PUBLIC_KEY': os.getenv('PAYMENT_PUBLIC_KEY', config.get('payment', 'PUBLIC_KEY', fallback='test_public_key_67890')),
    'RESULT_URL': os.getenv('RESULT_URL', config.get('payment', 'RESULT_URL', fallback='http://localhost:5000/payment/result')),
    'SERVER_URL': os.getenv('SERVER_URL', config.get('payment', 'SERVER_URL', fallback='http://localhost:5000/callback'))
}

# Логування транзакцій (в реальному проекті використовуйте базу даних)
transactions_log = []


def generate_signature_payment(data, private_key):
    """
    Генерація signature для ініціалізації платежу
    
    Формула: base64_encode(sha1(private_key + amount + currency + public_key + 
                                order_id + type + description + result_url + server_url))
    
    Args:
        data: dict з даними платежу
        private_key: приватний ключ
        
    Returns:
        str: base64-encoded signature
    """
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
    
    # SHA-1 хеш
    sha1_hash = hashlib.sha1(signature_string.encode('utf-8')).digest()
    
    # Base64 encode
    signature = base64.b64encode(sha1_hash).decode('utf-8')
    
    return signature


def generate_signature_callback(data, private_key):
    """
    Генерація signature для перевірки callback від платіжної системи
    
    Формула: base64_encode(sha1(private_key + amount + currency + public_key + 
                                order_id + type + description + status + 
                                transaction_id + sender_phone))
    
    Args:
        data: dict з даними callback
        private_key: приватний ключ
        
    Returns:
        str: base64-encoded signature
    """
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
    
    # SHA-1 хеш
    sha1_hash = hashlib.sha1(signature_string.encode('utf-8')).digest()
    
    # Base64 encode
    signature = base64.b64encode(sha1_hash).decode('utf-8')
    
    return signature


@app.route('/')
def index():
    """Головна сторінка з платіжною формою"""
    # Передаємо config дані в шаблон
    template = open('payment_form.html', 'r', encoding='utf-8').read()
    template = template.replace('{{ PUBLIC_KEY }}', CONFIG['PUBLIC_KEY'])
    template = template.replace('{{ RESULT_URL }}', CONFIG['RESULT_URL'])
    template = template.replace('{{ SERVER_URL }}', CONFIG['SERVER_URL'])
    return render_template_string(template)


@app.route('/api/generate-signature', methods=['POST'])
def api_generate_signature():
    """
    API endpoint для генерації signature для платіжної форми
    (використовується фронтендом для безпечної генерації підпису)
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Немає даних'}), 400
        
        # Генеруємо signature
        signature = generate_signature_payment(data, CONFIG['PRIVATE_KEY'])
        
        return jsonify({
            'signature': signature,
            'success': True
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/callback', methods=['POST', 'OPTIONS'])
def callback():
    """
    Callback endpoint для отримання повідомлень від платіжної системи про статус платежу
    Це критично важливий endpoint для безпеки!
    """
    # Обробка CORS preflight запиту
    if request.method == 'OPTIONS':
        response = jsonify({'status': 'ok'})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST')
        return response
    
    try:
        app.logger.info(f'Callback отримано! Method: {request.method}, Headers: {dict(request.headers)}')
        app.logger.info(f'Callback form data: {dict(request.form)}')
        
        # Платіжна система відправляє дані у форматі data та signature
        received_data = request.form.get('data')
        received_signature = request.form.get('signature')
        
        app.logger.info(f'Callback: received_data={received_data[:50] if received_data else None}...')
        app.logger.info(f'Callback: received_signature={received_signature}')
        
        if not received_data or not received_signature:
            app.logger.error('Callback: Відсутні дані або signature')
            return jsonify({'error': 'Відсутні обов\'язкові поля'}), 400
        
        # Декодуємо дані (платіжна система відправляє base64-encoded JSON)
        try:
            decoded_data = base64.b64decode(received_data).decode('utf-8')
            callback_data = json.loads(decoded_data)
        except Exception as e:
            app.logger.error(f'Callback: Помилка декодування даних: {e}')
            return jsonify({'error': 'Помилка декодування даних'}), 400
        
        # Генеруємо власний signature для перевірки
        calculated_signature = generate_signature_callback(
            callback_data, 
            CONFIG['PRIVATE_KEY']
        )
        
        # Перевірка автентичності
        if received_signature != calculated_signature:
            app.logger.error(f'Callback: Невірний signature! Отримано: {received_signature}, Очікується: {calculated_signature}')
            app.logger.error(f'Callback: Дані: {callback_data}')
            return jsonify({'error': 'Невірний signature - можлива спроба підробки!'}), 403
        
        # Signature валідний - обробляємо платеж
        status = callback_data.get('status', 'unknown')
        transaction_id = callback_data.get('transaction_id', '')
        order_id = callback_data.get('order_id', '')
        amount = callback_data.get('amount', '')
        currency = callback_data.get('currency', '')
        
        # Логуємо транзакцію
        transaction_log = {
            'timestamp': datetime.now().isoformat(),
            'status': status,
            'transaction_id': transaction_id,
            'order_id': order_id,
            'amount': amount,
            'currency': currency,
            'data': callback_data,
            'verified': True
        }
        transactions_log.append(transaction_log)
        
        app.logger.info(f'Callback: Успішно оброблено транзакцію {transaction_id}, статус: {status}')
        
        # Обробка різних статусів
        if status == 'success':
            # Платіж успішний - оновлюємо статус замовлення в БД
            # TODO: Додати логіку оновлення бази даних
            pass
        elif status == 'failure':
            # Платіж не вдався
            # TODO: Додати логіку обробки невдалого платежу
            pass
        elif status == 'wait_secure':
            # Платіж очікує додаткової перевірки
            # TODO: Додати логіку обробки
            pass
        
        # Повертаємо успішну відповідь платіжній системі
        response = jsonify({
            'status': 'ok',
            'message': 'Callback оброблено успішно'
        })
        response.headers.add('Access-Control-Allow-Origin', '*')
        return response, 200
    
    except Exception as e:
        app.logger.error(f'Callback: Помилка обробки: {e}')
        return jsonify({'error': 'Помилка обробки callback'}), 500


@app.route('/payment/result', methods=['GET', 'POST'])
def payment_result():
    """
    Сторінка результату платежу (result_url)
    Користувач перенаправляється сюди після завершення оплати
    """
    result_html = """
    <!DOCTYPE html>
    <html lang="uk">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Результат платежу</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: #000000;
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                padding: 20px;
            }
            .container {
                background: #ffffff;
                border: 1px solid #333;
                border-radius: 8px;
                padding: 40px;
                max-width: 500px;
                width: 100%;
                text-align: center;
            }
            h1 { 
                color: #000000; 
                margin-bottom: 20px; 
            }
            .success { 
                color: #000000; 
            }
            .error { 
                color: #000000; 
            }
            .info { 
                background: #f5f5f5; 
                padding: 15px; 
                border-radius: 4px; 
                margin: 20px 0; 
                color: #333;
            }
            a {
                display: inline-block;
                margin-top: 20px;
                padding: 12px 30px;
                background: #555;
                color: white;
                text-decoration: none;
                border-radius: 4px;
                font-weight: 600;
                transition: background 0.2s;
            }
            a:hover {
                background: #666;
            }
            a:active {
                background: #444;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Результат платежу</h1>
            <div class="info">
                <p>Платіж оброблено. Дякуємо за покупку!</p>
                <p>Деталі транзакції будуть надіслані на ваш email.</p>
            </div>
            <a href="/">
                Повернутися на головну
            </a>
        </div>
    </body>
    </html>
    """
    return render_template_string(result_html)


@app.route('/api/transactions', methods=['GET'])
def get_transactions():
    """
    API endpoint для перегляду логів транзакцій (для тестування)
    """
    return jsonify({
        'transactions': transactions_log,
        'count': len(transactions_log)
    })


@app.route('/test', methods=['GET'])
def test_page():
    """Тестова сторінка для перевірки роботи"""
    test_html = """
    <!DOCTYPE html>
    <html lang="uk">
    <head>
        <meta charset="UTF-8">
        <title>Тестова сторінка</title>
        <style>
            body { font-family: Arial, sans-serif; padding: 20px; max-width: 800px; margin: 0 auto; }
            .section { margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 8px; }
            pre { background: #f5f5f5; padding: 10px; border-radius: 4px; overflow-x: auto; }
        </style>
    </head>
    <body>
        <h1>Тестова сторінка платіжної системи</h1>
        
        <div class="section">
            <h2>1. Генерація Signature для платежу</h2>
            <p>Використовуйте endpoint: <code>POST /api/generate-signature</code></p>
            <pre>{
  "public_key": "YOUR_PUBLIC_KEY",
  "amount": "100.00",
  "currency": "UAH",
  "description": "Тестовий платіж",
  "order_id": "ORDER_123",
  "type": "buy",
  "result_url": "http://localhost:5000/payment/result",
  "server_url": "http://localhost:5000/callback"
}</pre>
        </div>
        
        <div class="section">
            <h2>2. Callback Endpoint</h2>
            <p>URL: <code>POST /callback</code></p>
            <p>Цей endpoint приймає повідомлення від платіжної системи та перевіряє signature</p>
        </div>
        
        <div class="section">
            <h2>3. Перегляд транзакцій</h2>
            <p><a href="/api/transactions">GET /api/transactions</a> - перегляд всіх оброблених транзакцій</p>
        </div>
        
        <div class="section">
            <h2>4. Платіжна форма</h2>
            <p><a href="/">Головна сторінка з формою</a></p>
        </div>
    </body>
    </html>
    """
    return render_template_string(test_html)


if __name__ == '__main__':
    print("=" * 60)
    print("Платіжна система запущена!")
    print("=" * 60)
    print(f"Головна сторінка: http://localhost:5000/")
    print(f"Тестова сторінка: http://localhost:5000/test")
    print(f"Callback URL: http://localhost:5000/callback")
    print(f"Result URL: http://localhost:5000/payment/result")
    print("=" * 60)
    print("ВАЖЛИВО: Налаштуйте PRIVATE_KEY та PUBLIC_KEY у CONFIG!")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)

