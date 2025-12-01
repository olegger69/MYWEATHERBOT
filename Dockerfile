# Базовый образ Python (облегчённый)
FROM python:3.10-slim

# Рабочая директория внутри контейнера
WORKDIR /usr/src/bot

# Сначала копируем только зависимости — для кэша
COPY requirements.txt ./

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь остальной код бота
COPY . .

# Команда запуска бота
CMD ["python", "bot.py"]
