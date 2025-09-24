import os
import shutil
import json
import firebase_admin
from firebase_admin import credentials, db

SERVICE_ACCOUNT_KEY_PATH = "dataengineeringlr3-firebase-adminsdk-fbsvc-e05de9777c.json"
DATABASE_URL = "https://dataengineeringlr3-default-rtdb.europe-west1.firebasedatabase.app/"

try:
    if not firebase_admin._apps:
        cred = credentials.Certificate(SERVICE_ACCOUNT_KEY_PATH)
        firebase_admin.initialize_app(cred, {
            'databaseURL': DATABASE_URL
        })
except FileNotFoundError:
    print(f"ПОМИЛКА: Файл-ключ не знайдено за шляхом '{SERVICE_ACCOUNT_KEY_PATH}'")
    db = None
except Exception as e:
    print(f"Сталася помилка під час ініціалізації Firebase: {e}")
    db = None


def fetch_from_firebase(date: str, feature: str):
    if db is None:
        print("Клієнт бази даних не ініціалізовано. Повертаю порожній список.")
        return []

    try:
        ref_path = f"metal_prices/{date}"
        data = db.reference(ref_path).get()

        if not data:
            return []

        formatted_data = [{"metal": metal_name, "price": price} for metal_name, price in data.items()]

        return [formatted_data]
    except Exception as e:
        print(f"Сталася помилка під час отримання даних з Realtime Database: {e}")
        return []


def run_job(date: str, feature: str, raw_dir: str):
    target_dir = os.path.join(raw_dir, feature, date)

    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)

    os.makedirs(target_dir)

    pages = fetch_from_firebase(date, feature)

    if not pages:
        print(f"Не знайдено даних для дати '{date}'. Файли не створено.")
        return

    if len(pages) == 1:
        file_path = os.path.join(target_dir, f"{date}.json")
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(pages[0], f, indent=4, ensure_ascii=False)
    else:
        for i, page in enumerate(pages):
            file_path = os.path.join(target_dir, f"sales_{date}_{i + 1}.json")
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(page, f, indent=4, ensure_ascii=False)

    print(f"Дані успішно збережено в {target_dir}")