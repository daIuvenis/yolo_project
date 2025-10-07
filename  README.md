# YOLO Brand Recognition System

Система автоматичного розпізнавання брендів товарів на основі YOLO з інтеграцією Django Admin та Telegram Bot.

## Структура проєкту

## Початок роботи

### 1. Встановлення залежностей

```bash
# Активувати віртуальне оточення
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Встановити залежності
pip install -r requirements.txt
```

###  Налаштування бази даних
```bash
# Створити міграції
python manage.py makemigrations
# Застосувати міграції
python manage.py migrate
# Створити суперюзера для admin панелі
python manage.py createsuperuser
```

### Налаштування .env файлу
Створіть файл .env з необхідними змінними:
``` env
DATABASE_URL=sqlite:///db.sqlite3
TELEGRAM_BOT_TOKEN=your_bot_token
SECRET_KEY=your_django_secret_key
```

### Використання системи
#### Статуси товарів
У системі використовуються три статуси:
- new - новий товар (щойно додано, чекає обробки)
- processed - оброблено (успішно пройшов розпізнавання YOLO)
- failed - помилка обробки
#### Робочий процес
Варіант 1: Автоматичний збір та обробка
``` bash
# 1. Запустити Django сервер (в окремому терміналі)
python manage.py runserver
python manage.py runserver 0.0.0.0:8000

# 2. Зібрати товари з джерел
python crawler.py

# 3. Обробити товари (YOLO розпізнавання)
python main.py
```

#### Варіант 2: Ручне додавання через Admin
``` bash
# 1. Запустити Django сервер
python manage.py runserver

# 2. Відкрити http://localhost:8000/admin
# 3. Додати Product зі статусом 'new'
# 4. Запустити обробку
python main.py
```

#### Варіант 3: Через Telegram Bot
``` bash
# Запустити Telegram бота
python telegram_bot/bot.py
```

### Перенавчання моделі
Коли накопичилось достатньо нових даних:
``` bash
python train/retrain.py
```

### Типові сценарії
Сценарій 1: Щоденна обробка нових товарів
``` bash
python crawler.py
python main.py
```

### Сценарій 2: Повний цикл з перенавчанням
``` bash
python crawler.py          # Збір даних
python main.py             # Обробка
python train/retrain.py  
```
### Моніторинг результатів
В Django Admin
Після обробки ви побачите:
Статус змінено з new → processed
Заповнене поле brand (розпізнаний бренд)
Заповнене поле confidence (впевненість моделі 0.0-1.0)
Посилання на оброблені зображення


### Перевірка через CLI

``` shell
# Переглянути статистику
python manage.py shell
>>> from web_admin.models import Product
>>> Product.objects.filter(status='processed').count()
>>> Product.objects.filter(status='new').count()
```

### API Endpoints
Система надає REST API для інтеграції:
1. GET /api/stats/ - статистика товарів
2. GET /api/brands/ - список всіх брендів
3. GET /api/brands/<brand>/products/ - товари конкретного бренду
4. GET /api/training-stats/ - статистика тренування


###  Корисні команди
``` bash
# Django
python manage.py runserver          # Запуск сервера
python manage.py migrate            # Застосувати міграції
python manage.py createsuperuser    # Створити admin користувача
python manage.py shell              # Django shell

# Обробка даних
python crawler.py                   # Збір товарів
python main.py                      # Обробка товарів
python train/retrain.py            # Перенавчання
```

### Налаштування
Додавання нових джерел даних
Відредагуйте crawler.py для додавання нових джерел:
``` python
# Додати нові URL або API endpoints
sources = [
    'https://example.com/products',
    # ... інші джерела
]
```

### Налаштування YOLO моделі
- В core/processor.py можна змінити:
- Поріг впевненості (confidence threshold)
- Розмір вхідних зображень
- Параметри моделі 
