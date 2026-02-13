# Alice-OpenClaw Connector

Webhook сервер для подключения Яндекс Алисы к OpenClaw.

## Быстрый старт

### 1. Запуск локально

```bash
cd ~/workspace/alice-connector
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python server.py
```

Сервер запустится на `http://localhost:8095`

### 2. Деплой через Docker

```bash
docker build -t alice-connector .
docker run -d --name alice-connector \
  --network host \
  -e OPENCLAW_GATEWAY_WS=ws://127.0.0.1:18789/ws \
  -e OPENCLAW_GATEWAY_TOKEN=your_token \
  alice-connector
```

### 3. Настройка навыка в Яндекс Диалогах

1. Зайди на https://dialogs.yandex.ru/developer/
2. Создай новый навык → "Навык в Алисе"
3. Заполни:
   - **Название:** Claw
   - **Активационная фраза:** Открой Claw / Запусти Claw
   - **Backend:** Webhook URL
   - **URL:** `https://alice.adntgv.com/alice` (нужен HTTPS!)

### 4. Туннель для тестирования

Для локального тестирования нужен HTTPS. Варианты:

**Cloudflare Tunnel:**
```bash
cloudflared tunnel --url http://localhost:8095
```

**Или деплой на сервер с HTTPS** (Coolify/Traefik).

## Архитектура

```
Алиса → Webhook (8095) → WebSocket → OpenClaw Gateway (18789)
```

## Команды

- "Привет" — начало диалога
- Любой вопрос — передаётся в OpenClaw
- "Выход" / "Пока" — завершение

## Ограничения

- Таймаут Алисы: 4.5 сек (ответы должны быть быстрыми)
- Максимум 1024 символа в ответе
- Нет поддержки изображений (пока)
