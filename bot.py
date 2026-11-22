import os
import json
import urllib.parse
import urllib.request

# читаем файл .env и записываем переменные в окружение
if os.path.exists('.env'):
    with open('.env', 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

# обязательные настройки из окружения
BASE_URL = os.environ["BASE_URL"]
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]


def request_telegram_bot_api(method, **params):
    url = f"{BASE_URL}/bot{TELEGRAM_TOKEN}/{method}"

    # подготавливаем данные для POST-запроса
    encoded_params = {}
    for key, value in params.items():
        if isinstance(value, (dict, list)):
            encoded_params[key] = json.dumps(value)
        else:
            encoded_params[key] = value

    request = urllib.request.Request(
        url,
        data=urllib.parse.urlencode(encoded_params).encode(),
        method="POST",
    )
    with urllib.request.urlopen(request) as r:
        payload = json.loads(r.read())

    if not payload["ok"]:
        raise RuntimeError(payload["description"])
    return payload["result"]


offset = 0

print("Бот запущен...")

while True:
    try:
        updates = request_telegram_bot_api(
            "getUpdates",
            offset=offset,
            timeout=30,
            allowed_updates=["message"],
        )

        for update in updates:
            offset = max(offset, update["update_id"] + 1)

            if "message" in update and "text" in update["message"]:
                message = update["message"]

                request_telegram_bot_api(
                    "sendMessage",
                    chat_id=message["chat"]["id"],
                    text=message["text"],
                )
                print(".")

    except Exception as e:
        print(f"Ошибка: {e}")