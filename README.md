# Telegram booking bot

A small, self-hosted Telegram bot that lets clients book a service without messaging you: they pick a service, a day and a free time, share their phone number, and you get the booking in Telegram. The bot reminds clients before the visit and lets them cancel.

Made by [Native Solutions](https://nativesolutions.dev/) as a starting point for barbershops, beauty salons, tutors, clinics and any business that works by appointment. Want a ready, customised version with payments, Google Sheets or CRM? See [booking bots by Native Solutions](https://nativesolutions.dev/bot-dlia-zapysu/).

## Features

- Services with price and duration from a simple `config.yaml`
- Free slots calculated from working hours and existing bookings, no double booking
- Phone number via Telegram's "share contact" button
- New bookings and cancellations sent to you or your team chat
- Automatic reminder before the visit
- `/my` command: clients see and cancel their bookings
- SQLite storage, no external database

## Quick start

1. Create a bot with [@BotFather](https://t.me/BotFather) and copy the token.
2. Copy `config.example.yaml` to `config.yaml` and set your services, hours and texts.
3. Copy `.env.example` to `.env`, add the token and your chat id (find it with [@userinfobot](https://t.me/userinfobot)).
4. Run:

```bash
pip install -r requirements.txt
export $(cat .env | xargs)
python bot.py
```

Or with Docker:

```bash
docker build -t booking-bot .
docker run -d --env-file .env -v $PWD/config.yaml:/app/config.yaml -v $PWD/data:/data -e DB_PATH=/data/bookings.db booking-bot
```

## Tests

```bash
pip install pytest
pytest
```

## Limits

This is a minimal version: one calendar for the whole business, no payments, no admin panel. It is meant to be read and extended.

---

### Українською

Простий телеграм-бот для запису клієнтів: послуга, день, вільний час, номер телефону, нагадування перед візитом і скасування. Записи приходять вам у Telegram. Налаштування в одному файлі `config.yaml`. Якщо потрібна готова версія під ваш бізнес з оплатою, кількома майстрами чи CRM, подивіться [бот для запису клієнтів від Native Solutions](https://nativesolutions.dev/bot-dlia-zapysu/).

## License

MIT
