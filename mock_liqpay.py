#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mock LiqPay API Server
Імітує роботу LiqPay API для тестування без реєстрації
"""

from flask import Flask, request, redirect, render_template_string, jsonify
import hashlib
import base64
import json
import time
import random
import requests
from urllib.parse import urlencode, parse_qs

app = Flask(__name__)

# Тестові ключі (можна використовувати будь-які)
MOCK_PRIVATE_KEY = 'test_private_key_12345'
MOCK_PUBLIC_KEY = 'test_public_key_67890'

# Зберігання платежів для симуляції
pending_payments = {}


def generate_signature_callback(data, private_key):
    """Генерація signature для callback (така ж як у реальному LiqPay)"""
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


@app.route('/api/pay', methods=['GET', 'POST'])
def mock_pay():
    """
    Імітація LiqPay /api/pay endpoint
    Приймає POST з даними платежу та показує симуляцію платіжної сторінки
    """
    if request.method == 'GET':
        # Показуємо форму для тестування
        return render_template_string("""
        <!DOCTYPE html>
        <html lang="uk">
        <head>
            <meta charset="UTF-8">
            <title>Mock LiqPay - Тестовий платіж</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    max-width: 600px;
                    margin: 50px auto;
                    padding: 20px;
                    background: #f5f5f5;
                }
                .container {
                    background: white;
                    padding: 30px;
                    border-radius: 10px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }
                h1 { color: #333; }
                .info { background: #e3f2fd; padding: 15px; border-radius: 5px; margin: 20px 0; }
                .form-group { margin: 15px 0; }
                label { display: block; margin-bottom: 5px; font-weight: bold; }
                input, select { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px; }
                button {
                    background: #4CAF50;
                    color: white;
                    padding: 12px 30px;
                    border: none;
                    border-radius: 5px;
                    cursor: pointer;
                    font-size: 16px;
                    margin: 10px 5px;
                }
                button.danger { background: #f44336; }
                .status { padding: 10px; margin: 10px 0; border-radius: 5px; }
                .success { background: #d4edda; color: #155724; }
                .failure { background: #f8d7da; color: #721c24; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🧪 Mock LiqPay - Тестовий платіж</h1>
                <div class="info">
                    <strong>Це імітація платіжної системи для тестування!</strong><br>
                    Використовуйте цю сторінку для симуляції платежів без реєстрації в LiqPay.
                </div>
                <p>Для тестування відправте POST-запит з даними платежу або використайте форму на головній сторінці.</p>
            </div>
        </body>
        </html>
        """)
    
    # Обробка POST запиту
    payment_data = request.form.to_dict()
    
    # Перевірка обов'язкових полів
    required_fields = ['public_key', 'amount', 'currency', 'description', 'signature']
    missing_fields = [field for field in required_fields if not payment_data.get(field)]
    
    if missing_fields:
        return f"Помилка: Відсутні обов'язкові поля: {', '.join(missing_fields)}", 400
    
    # Зберігаємо платіж для подальшої обробки
    order_id = payment_data.get('order_id', f'ORDER_{int(time.time())}')
    transaction_id = f'TXN_{int(time.time())}_{random.randint(1000, 9999)}'
    
    pending_payments[order_id] = {
        'payment_data': payment_data,
        'transaction_id': transaction_id,
        'timestamp': time.time()
    }
    
    # Показуємо симуляцію платіжної сторінки
    result_url = payment_data.get('result_url', 'http://localhost:5000/payment/result')
    server_url = payment_data.get('server_url', 'http://localhost:5000/callback')
    
    return render_template_string("""
    <!DOCTYPE html>
    <html lang="uk">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Mock LiqPay - Платіжна сторінка</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                padding: 20px;
            }
            .container {
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
                padding: 40px;
                max-width: 500px;
                width: 100%;
            }
            h1 {
                color: #333;
                margin-bottom: 20px;
                text-align: center;
            }
            .info {
                background: #fff3cd;
                border-left: 4px solid #ffc107;
                padding: 15px;
                margin-bottom: 20px;
                border-radius: 4px;
            }
            .payment-details {
                background: #f8f9fa;
                padding: 20px;
                border-radius: 8px;
                margin: 20px 0;
            }
            .detail-row {
                display: flex;
                justify-content: space-between;
                padding: 10px 0;
                border-bottom: 1px solid #e0e0e0;
            }
            .detail-row:last-child {
                border-bottom: none;
            }
            .detail-label {
                font-weight: 600;
                color: #555;
            }
            .detail-value {
                color: #333;
            }
            .amount {
                font-size: 32px;
                font-weight: bold;
                color: #667eea;
                text-align: center;
                margin: 20px 0;
            }
            .buttons {
                display: flex;
                gap: 10px;
                margin-top: 30px;
            }
            button {
                flex: 1;
                padding: 15px;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: 600;
                cursor: pointer;
                transition: transform 0.2s;
            }
            .btn-success {
                background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
                color: white;
            }
            .btn-failure {
                background: linear-gradient(135deg, #f44336 0%, #da190b 100%);
                color: white;
            }
            button:hover {
                transform: translateY(-2px);
            }
            .mock-badge {
                background: #ffc107;
                color: #333;
                padding: 5px 10px;
                border-radius: 20px;
                font-size: 12px;
                display: inline-block;
                margin-bottom: 10px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <span class="mock-badge">🧪 MOCK MODE - Тестовий режим</span>
            <h1>💳 Платіжна сторінка</h1>
            
            <div class="info">
                <strong>Увага!</strong> Це імітація платіжної системи для тестування.
                Оберіть результат платежу нижче.
            </div>
            
            <div class="payment-details">
                <div class="amount">{{ amount }} {{ currency }}</div>
                
                <div class="detail-row">
                    <span class="detail-label">Опис:</span>
                    <span class="detail-value">{{ description }}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Order ID:</span>
                    <span class="detail-value">{{ order_id }}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Transaction ID:</span>
                    <span class="detail-value">{{ transaction_id }}</span>
                </div>
            </div>
            
            <div class="buttons">
                <button class="btn-success" onclick="processPayment('success')">
                    ✅ Успішний платіж
                </button>
                <button class="btn-failure" onclick="processPayment('failure')">
                    ❌ Невдалий платіж
                </button>
            </div>
            
            <form id="callbackForm" method="POST" action="/mock/process-callback" style="display: none;">
                <input type="hidden" name="order_id" value="{{ order_id }}">
                <input type="hidden" name="status" id="callbackStatus">
                <input type="hidden" name="result_url" value="{{ result_url }}">
            </form>
        </div>
        
        <script>
            function processPayment(status) {
                // Встановлюємо статус та відправляємо форму на mock сервер
                document.getElementById('callbackStatus').value = status;
                document.getElementById('callbackForm').submit();
            }
        </script>
    </body>
    </html>
    """, 
    amount=payment_data.get('amount', '0.00'),
    currency=payment_data.get('currency', 'UAH'),
    description=payment_data.get('description', ''),
    order_id=order_id,
    transaction_id=transaction_id,
    public_key=payment_data.get('public_key', ''),
    type=payment_data.get('type', 'buy'),
    result_url=result_url,
    server_url=server_url,
    private_key=MOCK_PRIVATE_KEY
    )


@app.route('/api/status', methods=['GET'])
def mock_status():
    """Імітація перевірки статусу платежу"""
    order_id = request.args.get('order_id')
    if order_id in pending_payments:
        return jsonify({
            'status': 'success',
            'order_id': order_id,
            'transaction_id': pending_payments[order_id]['transaction_id']
        })
    return jsonify({'error': 'Payment not found'}), 404


@app.route('/mock/payments', methods=['GET'])
def list_payments():
    """Список всіх симульованих платежів (для тестування)"""
    return jsonify({
        'payments': pending_payments,
        'count': len(pending_payments)
    })


@app.route('/mock/generate-signature', methods=['POST'])
def mock_generate_signature():
    """Endpoint для генерації signature на клієнті (для безпеки краще на сервері)"""
    try:
        data = request.get_json()
        callback_data = data.get('data', {})
        private_key = data.get('private_key', MOCK_PRIVATE_KEY)
        
        signature = generate_signature_callback(callback_data, private_key)
        
        return jsonify({
            'signature': signature,
            'success': True
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/mock/process-callback', methods=['POST'])
def mock_process_callback():
    """
    Endpoint для обробки натискання кнопки на платіжній сторінці
    Відправляє callback на основний сервер
    """
    try:
        order_id = request.form.get('order_id')
        status = request.form.get('status')
        result_url = request.form.get('result_url', 'http://localhost:5000/payment/result')
        
        if not order_id or not status or order_id not in pending_payments:
            return "Помилка: Платіж не знайдено", 400
        
        payment_info = pending_payments[order_id]
        payment_data = payment_info['payment_data']
        transaction_id = payment_info['transaction_id']
        
        # Формуємо дані для callback
        callback_data = {
            'public_key': payment_data.get('public_key', ''),
            'amount': payment_data.get('amount', ''),
            'currency': payment_data.get('currency', ''),
            'description': payment_data.get('description', ''),
            'order_id': order_id,
            'type': payment_data.get('type', 'buy'),
            'status': status,
            'transaction_id': transaction_id,
            'sender_phone': '+380501234567'
        }
        
        # Генеруємо signature
        signature = generate_signature_callback(callback_data, MOCK_PRIVATE_KEY)
        
        # Кодуємо дані
        data_encoded = base64.b64encode(json.dumps(callback_data).encode('utf-8')).decode('utf-8')
        
        # Відправляємо callback на основний сервер
        server_url = payment_data.get('server_url', 'http://localhost:5000/callback')
        
        app.logger.info(f'Відправка callback на {server_url} для order_id={order_id}, status={status}')
        
        try:
            response = requests.post(
                server_url,
                data={
                    'data': data_encoded,
                    'signature': signature
                },
                timeout=5
            )
            
            app.logger.info(f'Callback відповідь: статус={response.status_code}, текст={response.text[:100]}')
            
            if response.status_code == 200:
                # Перенаправляємо на result_url
                return redirect(f"{result_url}?status={status}&order_id={order_id}")
            else:
                return f"Помилка callback: {response.status_code} - {response.text}", 500
                
        except requests.exceptions.RequestException as e:
            app.logger.error(f'Помилка відправки callback: {e}')
            return f"Помилка відправки callback: {e}", 500
        
    except Exception as e:
        app.logger.error(f'Помилка обробки callback: {e}')
        return f"Помилка: {e}", 500


if __name__ == '__main__':
    print("=" * 60)
    print("Mock LiqPay API Server запущено!")
    print("=" * 60)
    print(f"Mock API: http://localhost:5001/api/pay")
    print(f"Список платежів: http://localhost:5001/mock/payments")
    print("=" * 60)
    print("Використовуйте цей сервер замість реального LiqPay для тестування")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5001)

