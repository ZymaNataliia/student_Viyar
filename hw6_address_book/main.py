import pickle
from collections import UserDict
from datetime import date, datetime
from pathlib import Path

DATA_FILE = Path(__file__).with_name("address_book.pkl")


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

    def set_birthday(self, birthday):
        self.birthday = Birthday(birthday)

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

    def search(self, text):
        text = text.lower()
        result = []
        for record in self.data.values():
            if text in record.name.value.lower() or any(text in p.value for p in record.phones):
                result.append(record)
        return result

    def save_to_file(self, filename=DATA_FILE):
        with open(filename, "wb") as f:
            pickle.dump(self.data, f)

    @classmethod
    def load_from_file(cls, filename=DATA_FILE):
        book = cls()
        if Path(filename).exists():
            with open(filename, "rb") as f:
                book.data = pickle.load(f)
        return book


# bot

def input_error(func):
    def inner(*args):
        try:
            return func(*args)
        except KeyError:
            return "Contact not found"
        except ValueError as e:
            return str(e) or "Give me name and phone please"
        except IndexError:
            return "Enter user name"
    return inner


def get_record(book, name):
    record = book.find(name)
    if record is None:
        raise KeyError(name)
    return record


@input_error
def hello(book, *args):
    return "How can I help you?"


@input_error
def add_contact(book, *args):
    if len(args) != 2:
        raise ValueError("Give me name and phone please")
    name, phone = args
    record = book.find(name)
    if record is None:
        record = Record(name)
        record.add_phone(phone)
        book.add_record(record)
        return f"Contact {name} added"
    record.add_phone(phone)
    return f"Phone added to {name}"


@input_error
def change_phone(book, *args):
    if len(args) != 3:
        raise ValueError("Give me name, old phone and new phone please")
    name, old_phone, new_phone = args
    get_record(book, name).edit_phone(old_phone, new_phone)
    return f"Phone for {name} changed"


@input_error
def show_phone(book, *args):
    record = get_record(book, args[0])
    return "; ".join(p.value for p in record.phones) or "No phones"


@input_error
def add_birthday(book, *args):
    if len(args) != 2:
        raise ValueError("Give me name and birthday (DD.MM.YYYY) please")
    name, birthday = args
    get_record(book, name).set_birthday(birthday)
    return f"Birthday for {name} saved"


@input_error
def show_birthday(book, *args):
    record = get_record(book, args[0])
    if not record.birthday:
        return f"{record.name} has no birthday saved"
    return f"{record.birthday}, days left: {record.days_to_birthday()}"


@input_error
def delete_contact(book, *args):
    get_record(book, args[0])
    book.delete(args[0])
    return f"Contact {args[0]} deleted"


@input_error
def search_contacts(book, *args):
    found = book.search(args[0])
    if not found:
        return "Nothing found"
    return "\n".join(str(r) for r in found)


@input_error
def show_all(book, *args):
    if not book.data:
        return "No contacts yet"
    pages = []
    for number, page in enumerate(book.iterator(5), start=1):
        pages.append(f"--- page {number} ---")
        pages.extend(str(r) for r in page)
    return "\n".join(pages)


COMMANDS = {
    "hello": hello,
    "add": add_contact,
    "change": change_phone,
    "phone": show_phone,
    "birthday": add_birthday,
    "show birthday": show_birthday,
    "delete": delete_contact,
    "search": search_contacts,
    "show all": show_all,
}

EXIT_COMMANDS = ("good bye", "close", "exit")


def parse_input(text):
    lower = text.lower()
    for command in sorted(list(COMMANDS) + list(EXIT_COMMANDS), key=len, reverse=True):
        if lower == command or lower.startswith(command + " "):
            return command, text[len(command):].split()
    return None, []


def main():
    book = AddressBook.load_from_file()
    print(f"Loaded contacts: {len(book)}")

    while True:
        try:
            text = input(">>> ").strip()
        except (EOFError, KeyboardInterrupt):
            text = "exit"
        command, args = parse_input(text)

        if command in EXIT_COMMANDS:
            book.save_to_file()
            print("Good bye!")
            break
        if command is None:
            print("Unknown command")
            continue

        print(COMMANDS[command](book, *args))


if __name__ == "__main__":
    main()
