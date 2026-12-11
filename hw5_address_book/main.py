from collections import UserDict
from datetime import date, datetime


class Field:
    def __init__(self, value):
        self.value = value

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        self._value = new_value

    def __str__(self):
        return str(self.value)


class Name(Field):
    pass


class Phone(Field):
    @Field.value.setter
    def value(self, new_value):
        if not (len(new_value) == 10 and new_value.isdigit()):
            raise ValueError(f"Phone must contain 10 digits: {new_value}")
        self._value = new_value


class Birthday(Field):
    @Field.value.setter
    def value(self, new_value):
        if isinstance(new_value, str):
            try:
                new_value = datetime.strptime(new_value, "%d.%m.%Y").date()
            except ValueError:
                raise ValueError(f"Birthday must be in format DD.MM.YYYY: {new_value}")
        if not isinstance(new_value, date):
            raise ValueError("Birthday must be a date")
        if new_value > date.today():
            raise ValueError("Birthday can't be in the future")
        self._value = new_value

    def __str__(self):
        return self.value.strftime("%d.%m.%Y")


class Record:
    def __init__(self, name, birthday=None):
        self.name = Name(name)
        self.phones = []
        self.birthday = Birthday(birthday) if birthday else None

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):
        self.phones = [p for p in self.phones if p.value != phone]

    def edit_phone(self, old_phone, new_phone):
        for p in self.phones:
            if p.value == old_phone:
                p.value = new_phone
                return
        raise ValueError(f"Phone {old_phone} not found")

    def find_phone(self, phone):
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def days_to_birthday(self):
        if not self.birthday:
            return None
        today = date.today()
        bday = self.birthday.value
        for year in (today.year, today.year + 1):
            try:
                next_bday = bday.replace(year=year)
            except ValueError:
                # 29.02
                next_bday = date(year, 2, 28)
            if next_bday >= today:
                return (next_bday - today).days

    def __str__(self):
        text = f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}"
        if self.birthday:
            text += f", birthday: {self.birthday}"
        return text


class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        self.data.pop(name, None)

    def iterator(self, n=10):
        page = []
        for record in self.data.values():
            page.append(record)
            if len(page) == n:
                yield page
                page = []
        if page:
            yield page


if __name__ == "__main__":
    book = AddressBook()

    john = Record("John", "15.06.1990")
    john.add_phone("1234567890")
    book.add_record(john)

    jane = Record("Jane")
    jane.add_phone("9876543210")
    book.add_record(jane)

    for name in ["Ann", "Bob", "Kate"]:
        r = Record(name)
        r.add_phone("0501234567")
        book.add_record(r)

    print("Days to John's birthday:", john.days_to_birthday())
    print("Jane has no birthday:", jane.days_to_birthday())

    for number, page in enumerate(book.iterator(2), start=1):
        print(f"--- page {number} ---")
        for record in page:
            print(record)

    try:
        john.add_phone("123")
    except ValueError as e:
        print("Error:", e)

    try:
        Record("Tom", "31.02.2000")
    except ValueError as e:
        print("Error:", e)
