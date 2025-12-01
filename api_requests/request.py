import json
import requests
from settings.api_config import geo_key, weather_key

def get_city_coord(city):
    """Получает координаты города через Яндекс.Геокодер"""
    payload = {'geocode': city, 'apikey': geo_key, 'format': 'json'}
    r = requests.get('https://geocode-maps.yandex.ru/1.x', params=payload)
    geo = json.loads(r.text)
    
    # Проверка на наличие результатов
    try:
        coords = geo['response']['GeoObjectCollection']['featureMember'][0]['GeoObject']['Point']['pos']
        return coords
    except (KeyError, IndexError):
        raise ValueError(f"Город '{city}' не найден")


def get_weather(city):
    """Получает данные о погоде для указанного города"""
    try:
        coordinates = get_city_coord(city).split()
        payload = {'lat': coordinates[1], 'lon': coordinates[0], 'lang': 'ru_RU'}
        r = requests.get('https://api.weather.yandex.ru/v2/forecast', params=payload, headers=weather_key)
        weather_data = json.loads(r.text)
        
        # Проверка на ошибки API
        if 'message' in weather_data:
            raise ValueError(f"Ошибка API: {weather_data['message']}")
        
        return weather_data
    except ValueError as e:
        print(f"[ОШИБКА] {e}")
        return None
    except Exception as e:
        print(f"[ОШИБКА] Неожиданная ошибка: {e}")
        return None


def translate_condition(condition):
    """Переводит код погодных условий на русский язык"""
    conditions = {
        'clear': 'ясно',
        'partly-cloudy': 'малооблачно',
        'cloudy': 'облачно с прояснениями',
        'overcast': 'пасмурно',
        'drizzle': 'морось',
        'light-rain': 'небольшой дождь',
        'rain': 'дождь',
        'moderate-rain': 'умеренно сильный дождь',
        'heavy-rain': 'сильный дождь',
        'continuous-heavy-rain': 'длительный сильный дождь',
        'showers': 'ливень',
        'wet-snow': 'дождь со снегом',
        'light-snow': 'небольшой снег',
        'snow': 'снег',
        'snow-showers': 'снегопад',
        'hail': 'град',
        'thunderstorm': 'гроза',
        'thunderstorm-with-rain': 'дождь с грозой',
        'thunderstorm-with-hail': 'гроза с градом'
    }
    return conditions.get(condition, condition)


def print_weather(weather_data):
    """Красиво выводит данные о погоде"""
    if weather_data and 'fact' in weather_data:
        fact = weather_data['fact']
        condition = translate_condition(fact.get('condition', 'N/A'))
        
        print("\n" + "="*50)
        print("           ТЕКУЩАЯ ПОГОДА")
        print("="*50)
        print(f"  Температура:      {fact.get('temp', 'N/A')}°C")
        print(f"  Ощущается как:    {fact.get('feels_like', 'N/A')}°C")
        print(f"  Влажность:        {fact.get('humidity', 'N/A')}%")
        print(f"  Давление:         {fact.get('pressure_mm', 'N/A')} мм рт. ст.")
        print(f"  Скорость ветра:   {fact.get('wind_speed', 'N/A')} м/с")
        print(f"  Условия:          {condition}")
        print("="*50)
        return True
    elif weather_data:
        print("\n[ОТЛАДКА] Полный ответ API:")
        print(json.dumps(weather_data, indent=2, ensure_ascii=False))
        return False
    else:
        print("\n[ОШИБКА] Не удалось получить данные о погоде")
        print("\nПроверьте:")
        print("   1. API ключ для Яндекс.Погоды в config.py")
        print("   2. Получите ключ: https://yandex.ru/dev/weather/")
        return False


# Пример использования:
if __name__ == '__main__':
    import sys
    
    # Проверяем, передан ли город через аргументы командной строки
    if len(sys.argv) > 1:
        city = ' '.join(sys.argv[1:])
    else:
        # Если не передан, запрашиваем у пользователя
        print("="*50)
        print("       ПОЛУЧЕНИЕ ДАННЫХ О ПОГОДЕ")
        print("="*50)
        city = input("\nВведите название города: ").strip()
        
        if not city:
            print("[ОШИБКА] Название города не может быть пустым!")
            sys.exit(1)
    
    print(f"\nПолучаем погоду для города: {city}")
    print("Ожидайте...")
    
    weather = get_weather(city)
    print_weather(weather)