# WhatsApp, Telegram and MAX bot examples: n8n, Python, Node.js, curl

Ready-to-run examples for the [TehProf Dialogs](https://dialogs.tehprof.kz/?lang=en&utm_source=github&utm_medium=repo&utm_content=api-examples) Gateway API. Your bot, website or n8n workflow receives customer messages and replies in WhatsApp, Telegram or MAX, while your team sees the same conversation in the shared inbox and in Bitrix24, Kommo (amoCRM) or 1C.

[Русский](README.ru.md) · [Қазақша](README.kk.md)

## What is inside

| Example | What it does |
|---|---|
| [`n8n/ai-reply-bot.json`](n8n/ai-reply-bot.json) | An AI agent answers customers in their language from your facts, remembers the last messages of each chat and hands over to a person when the facts have no answer |
| [`n8n/keyword-reply-bot.json`](n8n/keyword-reply-bot.json) | Replies by keywords, no AI needed |
| [`n8n/order-notification.json`](n8n/order-notification.json) | Your shop reports an order; the customer gets plain text inside the 24-hour window or an approved WhatsApp template outside it |
| [`python/bot.py`](python/bot.py) | A reply bot on the Python standard library |
| [`node/bot.mjs`](node/bot.mjs) | The same bot on Node.js, no packages |
| [`curl/quickstart.sh`](curl/quickstart.sh) | List lines, register a webhook, send a message, ask for the outcome |

Every bot here checks the delivery signature, skips repeated deliveries and never answers its own messages, service notices or WhatsApp groups.

## Quick start

1. Open TehProf Dialogs, **Settings → API**, and create a key. Tick the lines and the permissions *see lines*, *send messages* and *manage webhooks*. The `gw_…` key is shown once. No account yet? [Start with the free trial](https://dialogs.tehprof.kz/help/trial-payment-invoice/?lang=en&utm_source=github&utm_medium=repo&utm_content=api-examples).
2. Find your `channel_id`:

   ```bash
   export DIALOGS_KEY=gw_...
   bash curl/quickstart.sh channels
   ```
3. Register your public https address. Keep the `hmac_secret` from the reply: it signs every delivery.

   ```bash
   bash curl/quickstart.sh webhook https://your-service.example/dialogs 32
   ```
4. Start a bot:

   ```bash
   DIALOGS_SECRET=... python3 python/bot.py     # or: node node/bot.mjs
   ```

### n8n

In n8n choose **Import from file**, take a workflow from the `n8n` folder and follow the note on the canvas. You need one **Header Auth** credential (`Authorization`: `Bearer gw_…`) and, for the bots, a **Crypto** credential with the `hmac_secret`. The workflows use built-in nodes only and were run on n8n 3.7.5.

## Good to know

- **201 means accepted, not delivered.** The real outcome arrives later in the `statuses` stream, or ask `GET /commands/<client_msg_id>/`.
- **WhatsApp has a 24-hour window.** Do not count it yourself: `GET /allowed/` says whether plain text may go out now or only an approved template.
- **`client_msg_id` protects from doubles.** A repeated request with the same id is not delivered twice.
- **A bot and a person may both reply.** There is no exclusive handover in the API, so agree on when your bot stays silent.
- **Answer the webhook within 10 seconds** and do the work afterwards. Otherwise the delivery is repeated.
- **An AI bot without code** is built into TehProf Dialogs: [how it works](https://dialogs.tehprof.kz/help/ai-seller-bot/?lang=en&utm_source=github&utm_medium=repo&utm_content=api-examples).

## Tests

```bash
python3 tests/test_examples.py     # both bots against a local stand-in, no key needed
```

## Links

- [Gateway API: getting started](https://dialogs.tehprof.kz/help/gateway-api/?lang=en&utm_source=github&utm_medium=repo&utm_content=api-examples)
- [Webhooks and signature](https://dialogs.tehprof.kz/help/gateway-api-webhooks/?lang=en&utm_source=github&utm_medium=repo&utm_content=api-examples)
- [OpenAPI description](https://dialogs.tehprof.kz/api/v1/gw/schema/) for Postman, Insomnia or a client generator
- [MCP server](https://github.com/tehprof/tehprof-dialogs): the same inbox for ChatGPT, Claude, Cursor and Gemini
- Questions: support@tehprof.kz

MIT License. WhatsApp, Telegram, MAX, n8n and the CRMs named here belong to their owners.
