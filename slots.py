from datetime import date, datetime, time, timedelta


def parse_hhmm(value: str) -> time:
    h, m = value.split(":")
    return time(int(h), int(m))


def free_slots(day: date, hours: dict, duration_min: int, step_min: int,
               busy: list[tuple[datetime, datetime]], now: datetime) -> list[datetime]:
    """Start times on `day` where a service of `duration_min` fits inside working hours
    and does not overlap any busy interval. Past times are skipped."""
    key = day.strftime("%a").lower()[:3]
    span = hours.get(key)
    if not span:
        return []
    start = datetime.combine(day, parse_hhmm(span[0]))
    end = datetime.combine(day, parse_hhmm(span[1]))
    length = timedelta(minutes=duration_min)
    out, t = [], start
    while t + length <= end:
        if t > now and all(t + length <= b0 or t >= b1 for b0, b1 in busy):
            out.append(t)
        t += timedelta(minutes=step_min)
    return out
