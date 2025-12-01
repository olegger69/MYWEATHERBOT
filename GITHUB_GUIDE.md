# 📤 Как загрузить проект на GitHub

## Шаг 1: Создайте репозиторий на GitHub

1. Перейдите на [GitHub.com](https://github.com) и войдите в свой аккаунт
2. Нажмите на кнопку **"+"** в правом верхнем углу → **"New repository"**
3. Заполните форму:
   - **Repository name**: `MYWEATHERBOT` (или любое другое имя)
   - **Description**: `Telegram бот для получения информации о погоде`
   - Выберите **Public** или **Private** (рекомендую Private, если там есть API ключи)
   - **НЕ** ставьте галочки на "Add a README file", "Add .gitignore", "Choose a license" (у вас уже есть эти файлы)
4. Нажмите **"Create repository"**

## Шаг 2: Инициализируйте Git в вашем проекте

Откройте терминал (PowerShell или Command Prompt) в папке проекта и выполните:

```bash
# Перейдите в папку проекта
cd C:\Users\Oleg\Downloads\MYWEATHERBOT

# Инициализируйте Git репозиторий
git init

# Добавьте все файлы (кроме тех, что в .gitignore)
git add .

# Сделайте первый коммит
git commit -m "Initial commit: WeatherBot project"
```

## Шаг 3: Подключите локальный репозиторий к GitHub

После создания репозитория на GitHub, вы увидите страницу с инструкциями. Скопируйте URL вашего репозитория (он будет выглядеть примерно так: `https://github.com/ваш_username/MYWEATHERBOT.git`)

Затем выполните в терминале:

```bash
# Добавьте удаленный репозиторий (замените URL на ваш)
git remote add origin https://github.com/ваш_username/MYWEATHERBOT.git

# Переименуйте ветку в main (если нужно)
git branch -M main

# Загрузите код на GitHub
git push -u origin main
```

## Шаг 4: Проверьте результат

Перейдите на страницу вашего репозитория на GitHub - вы должны увидеть все файлы проекта!

## ⚠️ ВАЖНО: Проверьте, что секретные данные не попали в репозиторий

Перед загрузкой убедитесь, что файлы с API ключами и токенами **НЕ** будут загружены:

1. Проверьте `.gitignore` - там должны быть:
   - `settings/api_config.py`
   - `settings/bot_config.py` (если там токен)
   - `.env`
   - `venv/`

2. Проверьте, что эти файлы не добавлены в Git:
```bash
git status
```

Если вы видите `settings/api_config.py` или `settings/bot_config.py` в списке, они НЕ должны быть загружены!

## 🔒 Альтернатива: Создайте файлы-примеры

Чтобы другие могли использовать ваш проект, создайте файлы-примеры:

1. **Создайте `settings/api_config.example.py`:**
```python
# API ключ для Яндекс.Геокодера
# Получить можно здесь: https://developer.tech.yandex.ru/services/3
geo_key = 'ваш_ключ_здесь'

# API ключ для Яндекс.Погоды
# Получить можно здесь: https://yandex.ru/dev/weather/
weather_key = {'X-Yandex-API-Key': 'ваш_ключ_здесь'}
```

2. **Создайте `settings/bot_config.example.py`:**
```python
# Конфигурация бота
BOT_TOKEN = "ваш_токен_здесь"

# список Telegram‑ID админов
TG_BOT_ADMINS = [ваш_telegram_id]
```

3. **Добавьте в README.md инструкцию:**
```markdown
Скопируйте файлы-примеры:
- `settings/api_config.example.py` → `settings/api_config.py`
- `settings/bot_config.example.py` → `settings/bot_config.py`
И заполните их своими ключами.
```

## 📝 Полезные команды Git

```bash
# Проверить статус файлов
git status

# Добавить все изменения
git add .

# Сделать коммит
git commit -m "Описание изменений"

# Загрузить изменения на GitHub
git push

# Скачать изменения с GitHub
git pull

# Посмотреть историю коммитов
git log

# Отменить изменения в файле (до добавления в staging)
git checkout -- имя_файла
```

## 🚨 Если что-то пошло не так

### Если вы случайно загрузили файлы с секретами:

1. **Немедленно удалите их из Git:**
```bash
git rm --cached settings/api_config.py
git rm --cached settings/bot_config.py
git commit -m "Remove sensitive files"
git push
```

2. **Смените все API ключи и токены!** (они теперь публичны)

3. **Добавьте файлы в .gitignore** (если их там нет)

### Если нужно изменить URL репозитория:

```bash
# Удалить старый remote
git remote remove origin

# Добавить новый
git remote add origin https://github.com/новый_username/новое_имя.git

# Загрузить
git push -u origin main
```

## ✅ Готово!

Теперь ваш проект на GitHub! Вы можете:
- Поделиться ссылкой с другими
- Клонировать проект на другом компьютере
- Отслеживать изменения
- Сотрудничать с другими разработчиками

---

**Совет:** Регулярно делайте коммиты и загружайте изменения на GitHub, чтобы не потерять код!


