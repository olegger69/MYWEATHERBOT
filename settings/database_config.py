# # URL подключения к PostgreSQL внутри Docker
# url = "postgresql://postgres:postgres@db:5432/postgres"

# Для локального запуска поменяй на:
url = "postgresql://postgres:postgres@localhost:5432/postgres"




# Да, можно сделать так, чтобы один и тот же код работал и локально, и в Docker, без ручного переписывания URL. 
# Для этого обычно используют переменные окружения: локально хост будет localhost, а внутри Docker — db.​

# Как настроить database_config.py
# В settings/database_config.py сделай, например, так:

# import os

# DB_USER = os.getenv("DB_USER", "postgres")
# DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
# DB_NAME = os.getenv("DB_NAME", "postgres")
# DB_PORT = os.getenv("DB_PORT", "5432")

# # главное: хост берём из переменной, по умолчанию localhost
# DB_HOST = os.getenv("DB_HOST", "localhost")

# url = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Теперь:

# локально: просто python bot.py (используется localhost);

# через Docker (без IDE): из папки проекта:

# bash
# docker compose up -d --build
# и внутри контейнера bot будет использоваться хост db, как нужно в docker‑сети.​

# Так ты хранишь один универсальный код и можешь запускать и локально, и в Docker без ручного редактирования файла.
