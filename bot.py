import asyncio
import os
from datetime import date, datetime, timedelta

import yaml
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, Message,
                           ReplyKeyboardMarkup, ReplyKeyboardRemove)

from slots import free_slots
from storage import Storage

CFG = yaml.safe_load(open(os.getenv("CONFIG", "config.yaml"), encoding="utf-8"))
TEXT = CFG["texts"]
SERVICES = {str(i): s for i, s in enumerate(CFG["services"])}
db = Storage(os.getenv("DB_PATH", "bookings.db"))
dp = Dispatcher()


class Book(StatesGroup):
    contact = State()


def kb(rows):
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=t, callback_data=d) for t, d in r] for r in rows])


def fmt(dt: datetime) -> str:
    return dt.strftime("%d.%m %H:%M")


@dp.message(CommandStart())
async def start(m: Message, state: FSMContext):
    await state.clear()
    rows = [[(f"{s['name']} · {s['price']}", f"svc:{k}")] for k, s in SERVICES.items()]
    await m.answer(TEXT["welcome"], reply_markup=kb(rows))


@dp.callback_query(F.data.startswith("svc:"))
async def pick_day(c: CallbackQuery, state: FSMContext):
    key = c.data.split(":")[1]
    await state.update_data(service=key)
    today = date.today()
    days = [today + timedelta(days=i) for i in range(CFG["days_ahead"])]
    rows = [[(d.strftime("%a %d.%m"), f"day:{d.isoformat()}") for d in days[i:i + 3]] for i in range(0, len(days), 3)]
    await c.message.edit_text(TEXT["pick_day"], reply_markup=kb(rows))


@dp.callback_query(F.data.startswith("day:"))
async def pick_time(c: CallbackQuery, state: FSMContext):
    day = date.fromisoformat(c.data.split(":")[1])
    svc = SERVICES[(await state.get_data())["service"]]
    slots = free_slots(day, CFG["hours"], svc["minutes"], CFG["step_minutes"], db.busy(day.isoformat()), datetime.now())
    if not slots:
        return await c.answer(TEXT["no_slots"], show_alert=True)
    rows = [[(t.strftime("%H:%M"), f"time:{t.isoformat()}") for t in slots[i:i + 4]] for i in range(0, len(slots), 4)]
    await c.message.edit_text(TEXT["pick_time"], reply_markup=kb(rows))


@dp.callback_query(F.data.startswith("time:"))
async def ask_contact(c: CallbackQuery, state: FSMContext):
    await state.update_data(starts_at=c.data.split(":", 1)[1])
    await state.set_state(Book.contact)
    await c.message.delete()
    btn = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=TEXT["share_phone"], request_contact=True)]],
                              resize_keyboard=True, one_time_keyboard=True)
    await c.message.answer(TEXT["ask_contact"], reply_markup=btn)


@dp.message(Book.contact)
async def confirm(m: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    svc = SERVICES[data["service"]]
    starts = datetime.fromisoformat(data["starts_at"])
    ends = starts + timedelta(minutes=svc["minutes"])
    if any(starts < b1 and ends > b0 for b0, b1 in db.busy(starts.date().isoformat())):
        await state.clear()
        return await m.answer(TEXT["slot_taken"], reply_markup=ReplyKeyboardRemove())
    phone = m.contact.phone_number if m.contact else (m.text or "")
    name = m.from_user.full_name
    bid = db.add(m.from_user.id, name, phone, svc["name"], starts, ends)
    await state.clear()
    await m.answer(TEXT["booked"].format(service=svc["name"], time=fmt(starts)), reply_markup=ReplyKeyboardRemove())
    admin = os.getenv("ADMIN_CHAT_ID")
    if admin:
        await bot.send_message(admin, f"#{bid} {svc['name']}\n{fmt(starts)}\n{name}, {phone}")


@dp.message(Command("my"))
async def my(m: Message):
    rows = db.upcoming(m.from_user.id, datetime.now())
    if not rows:
        return await m.answer(TEXT["no_bookings"])
    for bid, service, starts in rows:
        await m.answer(f"{service}, {fmt(datetime.fromisoformat(starts))}",
                       reply_markup=kb([[(TEXT["cancel"], f"cancel:{bid}")]]))


@dp.callback_query(F.data.startswith("cancel:"))
async def cancel(c: CallbackQuery, bot: Bot):
    row = db.cancel(int(c.data.split(":")[1]), c.from_user.id)
    if not row:
        return await c.answer()
    await c.message.edit_text(TEXT["cancelled"])
    admin = os.getenv("ADMIN_CHAT_ID")
    if admin:
        await bot.send_message(admin, f"Cancelled: {row[0]}, {fmt(datetime.fromisoformat(row[1]))}, {row[2]}")


async def reminders(bot: Bot):
    while True:
        now = datetime.now()
        for bid, user_id, service, starts in db.due_reminders(now + timedelta(hours=CFG["remind_hours"]), now):
            await bot.send_message(user_id, TEXT["reminder"].format(service=service, time=fmt(datetime.fromisoformat(starts))))
            db.mark_reminded(bid)
        await asyncio.sleep(60)


async def main():
    bot = Bot(os.environ["BOT_TOKEN"])
    asyncio.create_task(reminders(bot))
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
