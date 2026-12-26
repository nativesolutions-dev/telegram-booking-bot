import sqlite3
from datetime import datetime


class Storage:
    def __init__(self, path: str):
        self.db = sqlite3.connect(path)
        self.db.execute("""create table if not exists bookings(
            id integer primary key, user_id integer, name text, phone text,
            service text, starts_at text, ends_at text, reminded integer default 0,
            cancelled integer default 0)""")
        self.db.commit()

    def add(self, user_id, name, phone, service, starts_at: datetime, ends_at: datetime) -> int:
        cur = self.db.execute(
            "insert into bookings(user_id,name,phone,service,starts_at,ends_at) values(?,?,?,?,?,?)",
            (user_id, name, phone, service, starts_at.isoformat(), ends_at.isoformat()))
        self.db.commit()
        return cur.lastrowid

    def busy(self, day_iso: str) -> list[tuple[datetime, datetime]]:
        rows = self.db.execute(
            "select starts_at, ends_at from bookings where cancelled=0 and starts_at like ?", (day_iso + "%",))
        return [(datetime.fromisoformat(a), datetime.fromisoformat(b)) for a, b in rows]

    def upcoming(self, user_id: int, now: datetime) -> list[tuple]:
        return self.db.execute(
            "select id, service, starts_at from bookings where user_id=? and cancelled=0 and starts_at>? order by starts_at",
            (user_id, now.isoformat())).fetchall()

    def cancel(self, booking_id: int, user_id: int) -> tuple | None:
        row = self.db.execute("select service, starts_at, name from bookings where id=? and user_id=? and cancelled=0",
                              (booking_id, user_id)).fetchone()
        if row:
            self.db.execute("update bookings set cancelled=1 where id=?", (booking_id,))
            self.db.commit()
        return row

    def due_reminders(self, until: datetime, now: datetime) -> list[tuple]:
        return self.db.execute(
            "select id, user_id, service, starts_at from bookings where cancelled=0 and reminded=0 and starts_at<=? and starts_at>?",
            (until.isoformat(), now.isoformat())).fetchall()

    def mark_reminded(self, booking_id: int):
        self.db.execute("update bookings set reminded=1 where id=?", (booking_id,))
        self.db.commit()
