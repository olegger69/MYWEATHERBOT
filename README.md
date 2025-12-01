# 🌤️ WeatherBot - Telegram бот для получения информации о погоде

Telegram-бот для получения актуальной информации о погоде в любом городе с использованием API Яндекс.Погоды. Бот сохраняет историю запросов и позволяет просматривать её с удобной пагинацией.

## ✨ Возможности

- 🌡️ **Погода в моём городе** - быстрый доступ к погоде в сохранённом городе
- 🔍 **Погода в другом месте** - получение погоды для любого города
- 📊 **История запросов** - просмотр всех предыдущих запросов с пагинацией
- ⚙️ **Настройка города** - сохранение вашего города для быстрого доступа
- 💾 **База данных** - все запросы сохраняются в PostgreSQL

## 🛠️ Технологии

- **Python 3.10+**
- **aiogram 3.x** - асинхронный фреймворк для Telegram Bot API
- **PostgreSQL** - база данных для хранения истории запросов
- **SQLAlchemy 2.0** - ORM для работы с базой данных
- **Docker** - контейнеризация приложения
- **Яндекс.Погода API** - получение данных о погоде
- **Яндекс.Геокодер API** - определение координат городов

## 📋 Требования

- Python 3.10 или выше
- PostgreSQL 15+
- Docker и Docker Compose (опционально, для контейнеризации)
- API ключи от Яндекс.Погоды и Яндекс.Геокодера

## 🚀 Установка и запуск

### Локальный запуск

1. **Клонируйте репозиторий:**
```bash
git clone <repository-url>
cd MYWEATHERBOT
```

2. **Создайте виртуальное окружение:**
```bash
python -m venv venv
```

3. **Активируйте виртуальное окружение:**
   - Windows:
   ```bash
   venv\Scripts\activate
   ```
   - Linux/Mac:
   ```bash
   source venv/bin/activate
   ```

4. **Установите зависимости:**
```bash
pip install -r requirements.txt
```

5. **Настройте конфигурацию:**

   - **Токен бота** (`settings/bot_config.py`):
   ```python
   BOT_TOKEN = "ваш_токен_от_BotFather"
   TG_BOT_ADMINS = [ваш_telegram_id]
   ```

   - **API ключи** (`settings/api_config.py`):
   ```python
   geo_key = 'ваш_ключ_геокодера'  # https://developer.tech.yandex.ru/services/3
   weather_key = {'X-Yandex-API-Key': 'ваш_ключ_погоды'}  # https://yandex.ru/dev/weather/
   ```

   - **База данных** (`settings/database_config.py`):
   ```python
   url = "postgresql://postgres:postgres@localhost:5432/postgres"
   ```

6. **Создайте базу данных PostgreSQL:**
```bash
createdb postgres
# или используйте pgAdmin/другой инструмент
```

7. **Запустите бота:**
```bash
python bot.py
```

### Запуск через Docker

1. **Настройте переменные окружения в `docker-compose.yml`:**
```yaml
services:
  bot:
    environment:
      DB_HOST: db
      DB_USER: postgres
      DB_PASSWORD: postgres
      DB_NAME: postgres
      DB_PORT: 5432
```

2. **Обновите `settings/database_config.py` для работы с переменными окружения:**
```python
import os

DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
DB_NAME = os.getenv("DB_NAME", "postgres")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_HOST = os.getenv("DB_HOST", "localhost")

url = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
```

3. **Запустите через Docker Compose:**
```bash
docker compose up -d --build
```

4. **Просмотр логов:**
```bash
docker compose logs -f bot
```

## 📁 Структура проекта

```
MYWEATHERBOT/
├── bot.py                 # Основной файл бота
├── requirements.txt       # Зависимости проекта
├── Dockerfile            # Конфигурация Docker образа
├── docker-compose.yml    # Конфигурация Docker Compose
├── README.md             # Документация
│
├── api_requests/         # Модуль для работы с API
│   ├── __init__.py
│   └── request.py        # Функции для получения погоды
│
├── database/             # Модуль для работы с БД
│   ├── __init__.py
│   ├── models.py         # SQLAlchemy модели
│   └── orm.py            # Функции для работы с БД
│
└── settings/             # Конфигурационные файлы
    ├── __init__.py
    ├── bot_config.py     # Настройки бота (токен, админы)
    ├── api_config.py     # API ключи
    └── database_config.py # Настройки подключения к БД
```

## 🎮 Использование

1. **Запустите бота** и найдите его в Telegram
2. **Отправьте команду** `/start` для начала работы
3. **Выберите действие:**
   - **Погода в моём городе** - если вы уже установили город
   - **Погода в другом месте** - введите название города
   - **История** - просмотрите все предыдущие запросы
   - **Установить свой город** - сохраните город для быстрого доступа

## 🔧 Настройка

### Получение API ключей

1. **Яндекс.Геокодер:**
   - Перейдите на https://developer.tech.yandex.ru/services/3
   - Зарегистрируйтесь и создайте ключ
   - Добавьте ключ в `settings/api_config.py`

2. **Яндекс.Погода:**
   - Перейдите на https://yandex.ru/dev/weather/
   - Зарегистрируйтесь и создайте ключ
   - Добавьте ключ в `settings/api_config.py`

3. **Telegram Bot Token:**
   - Найдите [@BotFather](https://t.me/BotFather) в Telegram
   - Отправьте команду `/newbot`
   - Следуйте инструкциям и получите токен
   - Добавьте токен в `settings/bot_config.py`

### Настройка базы данных

Бот автоматически создаст необходимые таблицы при первом запуске. Убедитесь, что:
- PostgreSQL запущен
- База данных создана
- Параметры подключения в `settings/database_config.py` корректны

## 🐛 Решение проблем

### Бот не отвечает

- Проверьте, что токен бота правильный
- Убедитесь, что бот запущен (`python bot.py`)
- Проверьте логи на наличие ошибок

### Ошибки подключения к БД

- Убедитесь, что PostgreSQL запущен
- Проверьте параметры подключения в `settings/database_config.py`
- Для Docker: убедитесь, что контейнер БД запущен (`docker compose ps`)

### Ошибки API

- Проверьте правильность API ключей
- Убедитесь, что ключи активны и не превышен лимит запросов
- Проверьте доступность API Яндекс.Погоды

## 📝 Лицензия

Этот проект создан в образовательных целях.

## 👨‍💻 Автор

Проект разработан для изучения работы с Telegram Bot API, PostgreSQL и Docker.

## 🤝 Вклад в проект

Если вы хотите внести свой вклад в проект:
1. Сделайте Fork проекта
2. Создайте ветку для новой функции (`git checkout -b feature/AmazingFeature`)
3. Зафиксируйте изменения (`git commit -m 'Add some AmazingFeature'`)
4. Отправьте в ветку (`git push origin feature/AmazingFeature`)
5. Откройте Pull Request

## 📞 Поддержка

Если у вас возникли вопросы или проблемы, создайте Issue в репозитории проекта.

---

**Приятного использования! 🌤️**

