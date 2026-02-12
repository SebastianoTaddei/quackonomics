import datetime


def current_month() -> datetime.date:
    today = datetime.date.today()
    return datetime.date(year=today.year, month=today.month, day=1)


def next_month(current_month: datetime.date) -> datetime.date:
    year = current_month.year + current_month.month // 12
    month = current_month.month % 12 + 1
    return datetime.date(year=year, month=month, day=1)
