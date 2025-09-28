import requests
import pandas as pd
import time
from datetime import datetime


def fetch_longs_short_ratio(symbol="BTCUSDT", period="1d", start_date=None, end_date=None):

    url = "https://fapi.binance.com/futures/data/globalLongShortAccountRatio"

    if start_date is None:
        start_date = (datetime.today() - pd.DateOffset(days=30)).strftime("%Y-%m-%d")

    if end_date is None:
        end_date = datetime.today().strftime("%Y-%m-%d")

    start_time = int(datetime.strptime(start_date, "%Y-%m-%d").timestamp() * 1000)
    end_time = int(datetime.strptime(end_date, "%Y-%m-%d").timestamp() * 1000)

    all_data = []
    limit = 500  # максимум разрешено API

    while start_time < end_time:
        params = {
            "symbol": symbol,
            "period": period,
            "limit": limit,
            "startTime": start_time,
            "endTime": end_time
        }

        r = requests.get(url, params=params)
        data = r.json()

        if isinstance(data, dict):  # если вернулась ошибка API
            print("Ошибка API:", data)
            break

        if not data:  # если данных больше нет
            break

        all_data.extend(data)

        # печатаем прогресс
        print("Получено:", pd.to_datetime(data[-1]["timestamp"], unit="ms"))

        # смещаемся на последний timestamp + 1
        last_ts = int(data[-1]["timestamp"])
        start_time = last_ts + 1

        time.sleep(0.2)  # защита от rate limit

    if not all_data:
        print("⚠ Данных не найдено")
        return pd.DataFrame()

    df = pd.DataFrame(all_data)
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    df = df.astype({"longAccount": "float", "shortAccount": "float", "longShortRatio": "float"})
    return df


# ===== Запуск =====
df = fetch_longs_short_ratio(symbol="BTCUSDT", period="1d")
if not df.empty:
    df.to_csv("btc_long_short_ratio.csv", index=False)
    print("✅ Сохранено в btc_long_short_ratio.csv")
    print(df.head())
else:
    print("⚠ CSV не создан, данных нет")
