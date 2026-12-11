from datetime import date, timedelta

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def next_birthday(birthday, today):
    for year in (today.year, today.year + 1):
        try:
            bday = birthday.replace(year=year)
        except ValueError:
            # 29.02 в невисокосний рік
            bday = date(year, 2, 28)
        if bday >= today:
            return bday


def get_birthdays_per_week(users):
    today = date.today()

    by_date = {}
    for user in users:
        bday = next_birthday(user["birthday"], today)
        first_name = user["name"].split()[0]
        by_date.setdefault(bday, []).append(first_name)

    result = {}
    for i in range(7):
        day = today + timedelta(days=i)
        if day not in by_date:
            continue
        day_name = WEEKDAYS[day.weekday()]
        # вихідні на понеділок
        if day.weekday() >= 5:
            day_name = "Monday"
        result.setdefault(day_name, []).extend(by_date[day])

    return result


if __name__ == "__main__":
    today = date.today()
    users = [
        {"name": "Bill Gates", "birthday": (today + timedelta(days=1)).replace(year=1992)},
        {"name": "Jan Koum", "birthday": (today + timedelta(days=3)).replace(year=1992)},
        {"name": "Kim Kardashian", "birthday": (today + timedelta(days=5)).replace(year=1992)},
        {"name": "Steve Jobs", "birthday": (today + timedelta(days=20)).replace(year=1992)},
    ]
    for day_name, names in get_birthdays_per_week(users).items():
        print(f"{day_name}: {', '.join(names)}")
