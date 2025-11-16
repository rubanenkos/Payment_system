# Приклад конфігураційного файлу
# Скопіюйте цей файл як config.py та заповніть своїми даними

# Отримайте ці ключі в особистому кабінеті платіжної системи
PAYMENT_PRIVATE_KEY = 'your_private_key_here'
PAYMENT_PUBLIC_KEY = 'your_public_key_here'

# URL для перенаправлення після оплати
RESULT_URL = 'http://localhost:5000/payment/result'

# URL для callback від платіжної системи (має бути доступний з інтернету!)
SERVER_URL = 'http://localhost:5000/callback'

# Для тестування можна використати ngrok для публічного доступу:
# ngrok http 5000
# Потім використайте отриманий URL як SERVER_URL

