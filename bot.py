import asyncio
import math

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command
from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

from settings import bot_config
from api_requests.request import get_weather
from database import orm


# ---------- Расшифровка кодов погоды ----------

CONDITION_MAP = {
    "clear": "ясно",
    "partly-cloudy": "малооблачно",
    "cloudy": "облачно с прояснениями",
    "overcast": "пасмурно",
    "drizzle": "морось",
    "light-rain": "небольшой дождь",
    "rain": "дождь",
    "moderate-rain": "умеренный дождь",
    "heavy-rain": "сильный дождь",
    "snow": "снег",
}

WIND_DIR_MAP = {
    "n": "северный",
    "ne": "северо-восточный",
    "e": "восточный",
    "se": "юго-восточный",
    "s": "южный",
    "sw": "юго-западный",
    "w": "западный",
    "nw": "северо-западный",
}

DAYTIME_MAP = {"d": "день", "n": "ночь"}

PREC_TYPE_MAP = {
    0: "без осадков",
    1: "дождь",
    2: "дождь со снегом",
    3: "снег",
    4: "град",
}


# ---------- FSM-состояния ----------

class ChoiceCityWeather(StatesGroup):
    waiting_city = State()


class SetUserCity(StatesGroup):
    waiting_user_city = State()


class HistoryState(StatesGroup):
    history_page = State()


# ---------- Клавиатуры ----------

def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="Погода в моём городе"),
                KeyboardButton(text="Погода в другом месте"),
            ],
            [
                KeyboardButton(text="История"),
                KeyboardButton(text="Установить свой город"),
            ],
            [
                KeyboardButton(text="Администратор"),
            ],
        ],
        resize_keyboard=True,
    )


def get_back_to_menu_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Меню")]],
        resize_keyboard=True,
    )


# ---------- Бот и диспетчер ----------

bot = Bot(token=bot_config.BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)


# ---------- Вспомогательные функции для истории ----------

REPORTS_PER_PAGE = 4


def build_history_keyboard(reports: list, page: int) -> InlineKeyboardMarkup:
    keyboard: list[list[InlineKeyboardButton]] = []
    total_pages = max(1, math.ceil(len(reports) / REPORTS_PER_PAGE))

    start = (page - 1) * REPORTS_PER_PAGE
    end = start + REPORTS_PER_PAGE

    for report in reports[start:end]:
        date = report.created_at
        text = f"{report.city} {date.day:02d}.{date.month:02d}.{date.year}"
        keyboard.append(
            [
                InlineKeyboardButton(
                    text=text,
                    callback_data=f"report_{report.id}",
                )
            ]
        )

    nav_row: list[InlineKeyboardButton] = []

    if page > 1:
        nav_row.append(
            InlineKeyboardButton(
                text="⬅ Назад",
                callback_data=f"history_prev_{page-1}",
            )
        )

    nav_row.append(
        InlineKeyboardButton(
            text=f"{page}/{total_pages}",
            callback_data="history_pageinfo",
        )
    )

    if page < total_pages:
        nav_row.append(
            InlineKeyboardButton(
                text="Вперёд ➡",
                callback_data=f"history_next_{page+1}",
            )
        )

    if nav_row:
        keyboard.append(nav_row)

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


# ---------- Хендлеры ----------

@dp.message(Command("start"))
async def start_message(message: types.Message, state: FSMContext):
    orm.add_user(message.from_user.id)

    markup = get_main_menu_keyboard()
    text = (
        f"Привет, {message.from_user.first_name}, "
        f"я бот, который расскажет тебе о погоде на сегодня"
    )
    await message.answer(text, reply_markup=markup)


@dp.message(F.text == "Меню")
async def start_message_menu(message: types.Message, state: FSMContext):
    await state.clear()
    markup = get_main_menu_keyboard()
    text = (
        f"Привет, {message.from_user.first_name}, "
        f"я бот, который расскажет тебе о погоде на сегодня"
    )
    await message.answer(text, reply_markup=markup)


# ----- История -----

@dp.message(F.text == "История")
async def history_start(message: types.Message, state: FSMContext):
    try:
        await state.clear()

        reports = orm.get_reports(message.from_user.id)
        print(f"DEBUG: reports count = {len(reports)}")

        if not reports:
            await message.answer("У вас пока нет сохранённых отчётов.")
            return

        page = 1
        await state.update_data(history_page=page)

        kb = build_history_keyboard(reports, page)
        await message.answer("История запросов:", reply_markup=kb)
    except Exception as e:
        import traceback
        traceback.print_exc()
        await message.answer(f"Произошла ошибка при получении истории: {e}")


# ----- Погода в моём городе -----

@dp.message(F.text == "Погода в моём городе")
async def get_user_city_weather(message: types.Message):
    tg_id = message.from_user.id
    city = orm.get_user_city(tg_id)

    if city is None:
        markup = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="Установить свой город")]],
            resize_keyboard=True,
        )
        text = "Пожалуйста, сначала установите город проживания."
        await message.answer(text, reply_markup=markup)
        return

    weather_data = get_weather(city)
    if not weather_data:
        await message.answer("Не удалось получить данные о погоде. Попробуйте позже.")
        return

    fact = weather_data.get("fact", {})

    temp = fact.get("temp")
    feels_like = fact.get("feels_like")
    temp_water = fact.get("temp_water")
    condition = fact.get("condition")
    icon = fact.get("icon")
    wind_speed = fact.get("wind_speed")
    wind_gust = fact.get("wind_gust")
    wind_dir = fact.get("wind_dir")
    pressure_mm = fact.get("pressure_mm")
    pressure_pa = fact.get("pressure_pa")
    humidity = fact.get("humidity")
    cloudness = fact.get("cloudness")
    prec_type = fact.get("prec_type")
    prec_strength = fact.get("prec_strength")
    phenom_icon = fact.get("phenom_icon")
    daytime = fact.get("daytime")
    polar = fact.get("polar")
    obs_time = fact.get("obs_time")

    condition_text = CONDITION_MAP.get(condition, condition or "нет данных")
    wind_dir_text = WIND_DIR_MAP.get(wind_dir, wind_dir or "нет данных")
    daytime_text = DAYTIME_MAP.get(daytime, daytime or "нет данных")
    prec_text = PREC_TYPE_MAP.get(prec_type, "неизвестно")

    orm.create_report(
        tg_id=tg_id,
        temp=temp,
        feels_like=feels_like,
        wind_speed=wind_speed,
        pressure_mm=pressure_mm,
        city=city,
        temp_water=temp_water,
        condition=condition,
        icon=icon,
        wind_gust=wind_gust,
        wind_dir=wind_dir,
        pressure_pa=pressure_pa,
        humidity=humidity,
        cloudness=cloudness,
        prec_type=prec_type,
        prec_strength=prec_strength,
        phenom_icon=phenom_icon,
        daytime=daytime,
        polar=polar,
        obs_time=obs_time,
    )

    text_lines = [
        f"Погода в {city}",
        f"Состояние: {condition_text}",
        f"Температура: {temp} °C (ощущается как {feels_like} °C)",
        f"Влажность: {humidity}% " if humidity is not None else "Влажность: нет данных",
        (
            f"Облачность: {int(cloudness * 100)}%"
            if cloudness is not None
            else "Облачность: нет данных"
        ),
        (
            f"Давление: {pressure_mm} мм рт. ст. ({pressure_pa} Па)"
            if pressure_pa is not None
            else f"Давление: {pressure_mm} мм рт. ст."
        ),
        (
            f"Ветер: {wind_speed} м/с, порывы до {wind_gust} м/с, {wind_dir_text}"
            if wind_gust is not None
            else f"Ветер: {wind_speed} м/с, {wind_dir_text}"
        ),
    ]

    if temp_water is not None:
        text_lines.append(f"Температура воды: {temp_water} °C")

    text_lines.append(
        f"Осадки: {prec_text}, интенсивность: {prec_strength or 'нет данных'}"
    )
    text_lines.append(
        f"Время наблюдения: {obs_time} (unix), {daytime_text}"
    )
    if polar:
        text_lines.append("Полярный день/ночь: да")

    text = "\n".join(text_lines)

    markup = get_back_to_menu_keyboard()
    await message.answer(text, reply_markup=markup)


# ----- Погода в другом месте -----

@dp.message(F.text == "Погода в другом месте")
async def city_start(message: types.Message, state: FSMContext):
    markup = get_back_to_menu_keyboard()
    text = "Введите название города:"
    await message.answer(text, reply_markup=markup)
    await state.set_state(ChoiceCityWeather.waiting_city)


@dp.message(ChoiceCityWeather.waiting_city)
async def city_chosen(message: types.Message, state: FSMContext):
    menu_buttons = [
        "Погода в моём городе",
        "Погода в другом месте",
        "История",
        "Установить свой город",
        "Меню",
        "Администратор",
    ]
    if message.text in menu_buttons:
        await state.clear()
        if message.text == "История":
            await history_start(message, state)
        return

    city = message.text.strip()

    if not city:
        await message.answer("Название города не может быть пустым. Введите ещё раз:")
        return

    await state.update_data(waiting_city=city)

    weather_data = get_weather(city)
    if not weather_data:
        await message.answer("Не удалось получить данные о погоде. Попробуйте другой город.")
        await state.clear()
        return

    fact = weather_data.get("fact", {})

    temp = fact.get("temp")
    feels_like = fact.get("feels_like")
    temp_water = fact.get("temp_water")
    condition = fact.get("condition")
    icon = fact.get("icon")
    wind_speed = fact.get("wind_speed")
    wind_gust = fact.get("wind_gust")
    wind_dir = fact.get("wind_dir")
    pressure_mm = fact.get("pressure_mm")
    pressure_pa = fact.get("pressure_pa")
    humidity = fact.get("humidity")
    cloudness = fact.get("cloudness")
    prec_type = fact.get("prec_type")
    prec_strength = fact.get("prec_strength")
    phenom_icon = fact.get("phenom_icon")
    daytime = fact.get("daytime")
    polar = fact.get("polar")
    obs_time = fact.get("obs_time")

    condition_text = CONDITION_MAP.get(condition, condition or "нет данных")
    wind_dir_text = WIND_DIR_MAP.get(wind_dir, wind_dir or "нет данных")
    daytime_text = DAYTIME_MAP.get(daytime, daytime or "нет данных")
    prec_text = PREC_TYPE_MAP.get(prec_type, "неизвестно")

    orm.create_report(
        tg_id=message.from_user.id,
        temp=temp,
        feels_like=feels_like,
        wind_speed=wind_speed,
        pressure_mm=pressure_mm,
        city=city,
        temp_water=temp_water,
        condition=condition,
        icon=icon,
        wind_gust=wind_gust,
        wind_dir=wind_dir,
        pressure_pa=pressure_pa,
        humidity=humidity,
        cloudness=cloudness,
        prec_type=prec_type,
        prec_strength=prec_strength,
        phenom_icon=phenom_icon,
        daytime=daytime,
        polar=polar,
        obs_time=obs_time,
    )

    text_lines = [
        f"Погода в {city}",
        f"Состояние: {condition_text}",
        f"Температура: {temp} °C (ощущается как {feels_like} °C)",
        f"Влажность: {humidity}% " if humidity is not None else "Влажность: нет данных",
        (
            f"Облачность: {int(cloudness * 100)}%"
            if cloudness is not None
            else "Облачность: нет данных"
        ),
        (
            f"Давление: {pressure_mm} мм рт. ст. ({pressure_pa} Па)"
            if pressure_pa is not None
            else f"Давление: {pressure_mm} мм рт. ст."
        ),
        (
            f"Ветер: {wind_speed} м/с, порывы до {wind_gust} м/с, {wind_dir_text}"
            if wind_gust is not None
            else f"Ветер: {wind_speed} м/с, {wind_dir_text}"
        ),
    ]

    if temp_water is not None:
        text_lines.append(f"Температура воды: {temp_water} °C")

    text_lines.append(
        f"Осадки: {prec_text}, интенсивность: {prec_strength or 'нет данных'}"
    )
    text_lines.append(
        f"Время наблюдения: {obs_time} (unix), {daytime_text}"
    )
    if polar:
        text_lines.append("Полярный день/ночь: да")

    text = "\n".join(text_lines)

    markup = get_main_menu_keyboard()
    await message.answer(text, reply_markup=markup)

    await state.clear()


# ----- Установить свой город -----

@dp.message(F.text == "Установить свой город")
async def set_user_city_start(message: types.Message, state: FSMContext):
    markup = get_back_to_menu_keyboard()
    text = "В каком городе вы живёте?"
    await message.answer(text, reply_markup=markup)
    await state.set_state(SetUserCity.waiting_user_city)


@dp.message(SetUserCity.waiting_user_city)
async def user_city_chosen(message: types.Message, state: FSMContext):
    menu_buttons = [
        "Погода в моём городе",
        "Погода в другом месте",
        "История",
        "Установить свой город",
        "Меню",
        "Администратор",
    ]
    if message.text in menu_buttons:
        await state.clear()
        if message.text == "История":
            await history_start(message, state)
        return

    city = message.text.strip()

    if not city:
        await message.answer("Название города не может быть пустым. Введите ещё раз:")
        return

    await state.update_data(waiting_user_city=city)
    user_data = await state.get_data()

    orm.set_user_city(message.from_user.id, user_data.get("waiting_user_city"))

    markup = get_main_menu_keyboard()
    text = f"Запомнил, {user_data.get('waiting_user_city')} — ваш город."
    await message.answer(text, reply_markup=markup)

    await state.clear()


# ----- История: callback -----

@dp.callback_query(F.data.startswith("history_"))
async def history_pagination(call: types.CallbackQuery, state: FSMContext):
    parts = call.data.split("_")
    action = parts[1]

    reports = orm.get_reports(call.from_user.id)
    if not reports:
        await call.message.edit_text("История пуста.")
        await call.answer()
        return

    data = await state.get_data()
    current_page = data.get("history_page", 1)
    total_pages = max(1, math.ceil(len(reports) / REPORTS_PER_PAGE))

    if action == "pageinfo":
        await call.answer(f"Страница {current_page} из {total_pages}.", show_alert=False)
        return

    if action in ("next", "prev"):
        new_page = int(parts[2])
        if new_page < 1 or new_page > total_pages:
            await call.answer("Нет такой страницы.", show_alert=False)
            return

        await state.update_data(history_page=new_page)
        kb = build_history_keyboard(reports, new_page)
        await call.message.edit_text("История запросов:", reply_markup=kb)
        await call.answer()
        return

    if action == "delete":
        report_id = int(parts[2])
        orm.delete_user_report(report_id)

        reports = orm.get_reports(call.from_user.id)
        if not reports:
            await call.message.edit_text("История пуста.")
            await call.answer("Отчёт удалён.")
            return

        total_pages = max(1, math.ceil(len(reports) / REPORTS_PER_PAGE))
        if current_page > total_pages:
            current_page = total_pages
            await state.update_data(history_page=current_page)

        kb = build_history_keyboard(reports, current_page)
        await call.message.edit_text("История запросов:", reply_markup=kb)
        await call.answer("Отчёт удалён.")
        return

    if action == "reports":
        page = int(parts[2])
        await state.update_data(history_page=page)

        kb = build_history_keyboard(reports, page)
        await call.message.edit_text("История запросов:", reply_markup=kb)
        await call.answer()
        return


@dp.callback_query(F.data.startswith("report_"))
async def history_show_report(call: types.CallbackQuery, state: FSMContext):
    report_id = int(call.data.split("_")[1])
    reports = orm.get_reports(call.from_user.id)

    report = next((r for r in reports if r.id == report_id), None)
    if not report:
        await call.answer("Отчёт не найден.", show_alert=True)
        return

    data = await state.get_data()
    page = data.get("history_page", 1)

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⬅ Назад к списку", callback_data=f"history_reports_{page}"
                ),
                InlineKeyboardButton(
                    text="Удалить отчёт", callback_data=f"history_delete_{report_id}"
                ),
            ]
        ]
    )

    text = (
        "Данные по запросу\n"
        f"Город: {report.city}\n"
        f"Температура: {report.temp} °C\n"
        f"Ощущается как: {report.feels_like} °C\n"
        f"Скорость ветра: {report.wind_speed} м/с\n"
        f"Давление: {report.pressure_mm} мм рт. ст.\n"
        f"Дата: {report.created_at.strftime('%d.%m.%Y %H:%M')}"
    )

    await call.message.edit_text(text=text, reply_markup=kb)
    await call.answer()


# ---------- Админ-панель ----------

USERS_PER_PAGE = 5


def is_admin(message: types.Message) -> bool:
    return message.from_user.id in getattr(bot_config, "TG_BOT_ADMINS", [])


@dp.message(F.text == "Администратор")
async def admin_panel(message: types.Message):
    if not is_admin(message):
        await message.answer("У вас нет прав администратора.")
        return

    markup = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Список пользователей")],
            [KeyboardButton(text="Меню")],
        ],
        resize_keyboard=True,
    )
    await message.answer("Админ-панель", reply_markup=markup)


def build_users_page(
    users_with_counts: list, page: int
) -> tuple[str, InlineKeyboardMarkup]:
    total_pages = max(1, math.ceil(len(users_with_counts) / USERS_PER_PAGE))
    page = max(1, min(page, total_pages))

    start = (page - 1) * USERS_PER_PAGE
    end = start + USERS_PER_PAGE
    chunk = users_with_counts[start:end]

    lines = ["Все мои пользователи:"]
    for user, reports_count in chunk:
        created = user.created_at.strftime("%d.%m.%Y %H:%M")
        lines.append(
            f"{user.id}) tg_id: {user.tg_id} | Подключился: {created} | Отчётов: {reports_count}"
        )

    text = "\n".join(lines)

    kb_rows: list[list[InlineKeyboardButton]] = []
    nav_row: list[InlineKeyboardButton] = []

    if page > 1:
        nav_row.append(
            InlineKeyboardButton(
                text="⬅ Назад",
                callback_data=f"admin_users_prev_{page-1}",
            )
        )

    nav_row.append(
        InlineKeyboardButton(
            text=f"{page}/{total_pages}",
            callback_data="admin_users_pageinfo",
        )
    )

    if page < total_pages:
        nav_row.append(
            InlineKeyboardButton(
                text="Вперёд ➡",
                callback_data=f"admin_users_next_{page+1}",
            )
        )

    if nav_row:
        kb_rows.append(nav_row)

    kb = InlineKeyboardMarkup(inline_keyboard=kb_rows)
    return text, kb


@dp.message(F.text == "Список пользователей")
async def admin_list_users(message: types.Message, state: FSMContext):
    if not is_admin(message):
        await message.answer("У вас нет прав администратора.")
        return

    users_with_counts = orm.get_all_users()
    if not users_with_counts:
        await message.answer("Пользователей пока нет.")
        return

    page = 1
    await state.update_data(admin_users_page=page)

    text, kb = build_users_page(users_with_counts, page)
    await message.answer(text, reply_markup=kb)


@dp.callback_query(F.data.startswith("admin_users_"))
async def admin_users_pagination(call: types.CallbackQuery, state: FSMContext):
    if call.from_user.id not in getattr(bot_config, "TG_BOT_ADMINS", []):
        await call.answer("Нет прав.", show_alert=True)
        return

    parts = call.data.split("_")
    action = parts[2]

    users_with_counts = orm.get_all_users()
    if not users_with_counts:
        await call.message.edit_text("Пользователей пока нет.")
        await call.answer()
        return

    data = await state.get_data()
    current_page = data.get("admin_users_page", 1)
    total_pages = max(1, math.ceil(len(users_with_counts) / USERS_PER_PAGE))

    if action == "pageinfo":
        await call.answer(f"Страница {current_page} из {total_pages}.", show_alert=False)
        return

    if action in ("next", "prev"):
        new_page = int(parts[3])
        if new_page < 1 or new_page > total_pages:
            await call.answer("Нет такой страницы.", show_alert=False)
            return

        await state.update_data(admin_users_page=new_page)
        text, kb = build_users_page(users_with_counts, new_page)
        await call.message.edit_text(text=text, reply_markup=kb)
        await call.answer()
        return


# ---------- Точка входа ----------

async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
