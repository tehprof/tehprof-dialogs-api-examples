# WhatsApp, Telegram және MAX боттарының мысалдары: n8n, Python, Node.js, curl

[TehProf Dialogs](https://dialogs.tehprof.kz/?lang=kk&utm_source=github&utm_medium=repo&utm_content=api-examples) API-іне арналған дайын мысалдар. Ботыңыз, сайтыңыз немесе n8n сценарийі клиенттің хабарламасын алып, WhatsApp, Telegram және MAX-та жауап береді. Қызметкерлер сол жазысуды ортақ терезеде және Битрикс24, amoCRM немесе 1С ішінде көреді.

[English](README.md) · [Русский](README.ru.md)

| Мысал | Не істейді |
|---|---|
| [`n8n/ai-reply-bot.json`](n8n/ai-reply-bot.json) | ЖИ клиентке өз тілінде, сіз берген деректер бойынша жауап береді, жауап табылмаса, әңгімені қызметкерге береді |
| [`n8n/keyword-reply-bot.json`](n8n/keyword-reply-bot.json) | Кілт сөздер бойынша жауап береді, ЖИ керек емес |
| [`n8n/order-notification.json`](n8n/order-notification.json) | Тапсырыс туралы хабарлайды: кәдімгі мәтін немесе мақұлданған WhatsApp үлгісі |
| [`python/bot.py`](python/bot.py), [`node/bot.mjs`](node/bot.mjs) | Қосымша пакетсіз жазылған бот |
| [`curl/quickstart.sh`](curl/quickstart.sh) | Желілер тізімі, вебхук, хабарлама жіберу |

## Неден бастау керек

1. TehProf Dialogs ішінде «Баптаулар → API» бөлімін ашып, кілт жасаңыз. `gw_…` кілті бір рет қана көрсетіледі.
2. `channel_id` нөмірін біліңіз: `DIALOGS_KEY=gw_... bash curl/quickstart.sh channels`.
3. Өз мекенжайыңызды тіркеңіз: `bash curl/quickstart.sh webhook https://сіздің-сервер/dialogs 32`. Жауаптағы `hmac_secret` мәнін сақтап қойыңыз.
4. Ботты іске қосыңыз: `DIALOGS_SECRET=... python3 python/bot.py`.

n8n үшін «Import from file» таңдап, `n8n` қалтасындағы сценарийді ашыңыз да, ондағы нұсқауды орындаңыз.

[API анықтамасы](https://dialogs.tehprof.kz/help/gateway-api/?lang=kk&utm_source=github&utm_medium=repo&utm_content=api-examples) · [Кодсыз дайын ЖИ-бот](https://dialogs.tehprof.kz/help/ai-seller-bot/?lang=kk&utm_source=github&utm_medium=repo&utm_content=api-examples) · support@tehprof.kz
