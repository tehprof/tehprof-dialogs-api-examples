# Примеры ботов для WhatsApp, Telegram и MAX: n8n, Python, Node.js, curl

Готовые примеры для API [TehProf Dialogs](https://dialogs.tehprof.kz/?utm_source=github&utm_medium=repo&utm_content=api-examples). Ваш бот, сайт или сценарий n8n получает сообщения клиентов и отвечает в WhatsApp, Telegram и MAX. Сотрудники видят ту же переписку в общем окне и в Битрикс24, amoCRM или 1С.

[English](README.md) · [Қазақша](README.kk.md)

| Пример | Что делает |
|---|---|
| [`n8n/ai-reply-bot.json`](n8n/ai-reply-bot.json) | ИИ отвечает клиенту на его языке по вашим фактам, помнит последние сообщения чата и передаёт разговор человеку, если ответа в фактах нет |
| [`n8n/keyword-reply-bot.json`](n8n/keyword-reply-bot.json) | Отвечает по ключевым словам, без ИИ |
| [`n8n/order-notification.json`](n8n/order-notification.json) | Магазин сообщает о заказе, клиент получает обычный текст или одобренный шаблон WhatsApp, если прошло больше 24 часов |
| [`python/bot.py`](python/bot.py) | Бот на Python без сторонних пакетов |
| [`node/bot.mjs`](node/bot.mjs) | Тот же бот на Node.js |
| [`curl/quickstart.sh`](curl/quickstart.sh) | Список линий, вебхук, отправка, исход отправки |

Каждый бот проверяет подпись, пропускает повторы и не отвечает на свои сообщения, служебные записи и группы WhatsApp.

## С чего начать

1. В TehProf Dialogs откройте «Настройки → API» и создайте ключ. Отметьте линии и права: видеть линии, отправлять сообщения, управлять вебхуками. Ключ `gw_…` показывается один раз. Нет аккаунта — [начните с бесплатной пробы](https://dialogs.tehprof.kz/help/trial-payment-invoice/?utm_source=github&utm_medium=repo&utm_content=api-examples).
2. Узнайте `channel_id`: `DIALOGS_KEY=gw_... bash curl/quickstart.sh channels`.
3. Укажите свой адрес: `bash curl/quickstart.sh webhook https://ваш-сервер/dialogs 32`. Сохраните `hmac_secret` из ответа.
4. Запустите бота: `DIALOGS_SECRET=... python3 python/bot.py`.

**n8n:** выберите «Import from file», возьмите сценарий из папки `n8n` и следуйте заметке на поле. Сценарии проверены на n8n 3.7.5 и собраны из встроенных узлов.

## Что важно знать

- Ответ 201 значит «принято», а не «доставлено». Итог приходит позже в потоке `statuses`.
- Окно 24 часа не считайте сами: `GET /allowed/` скажет, можно ли писать обычным текстом.
- Бот и сотрудник могут ответить одновременно. Решите заранее, когда бот молчит.
- Готовый ИИ-бот без кода уже есть в TehProf Dialogs: [как он работает](https://dialogs.tehprof.kz/help/ai-seller-bot/?utm_source=github&utm_medium=repo&utm_content=api-examples).

[Справка по API](https://dialogs.tehprof.kz/help/gateway-api/?utm_source=github&utm_medium=repo&utm_content=api-examples) · [Вебхуки и подпись](https://dialogs.tehprof.kz/help/gateway-api-webhooks/?utm_source=github&utm_medium=repo&utm_content=api-examples) · [Описание OpenAPI](https://dialogs.tehprof.kz/api/v1/gw/schema/) · support@tehprof.kz
