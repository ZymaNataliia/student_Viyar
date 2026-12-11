contacts = {}


def input_error(func):
    def inner(*args):
        try:
            return func(*args)
        except KeyError:
            return "Contact not found"
        except ValueError:
            return "Give me name and phone please"
        except IndexError:
            return "Enter user name"
    return inner


@input_error
def hello(*args):
    return "How can I help you?"


@input_error
def add_contact(*args):
    name, phone = args
    contacts[name] = phone
    return f"Contact {name} added"


@input_error
def change_contact(*args):
    name, phone = args
    if name not in contacts:
        raise KeyError(name)
    contacts[name] = phone
    return f"Phone for {name} changed"


@input_error
def show_phone(*args):
    name = args[0]
    return contacts[name]


@input_error
def show_all(*args):
    if not contacts:
        return "No contacts yet"
    return "\n".join(f"{name}: {phone}" for name, phone in contacts.items())


COMMANDS = {
    "hello": hello,
    "add": add_contact,
    "change": change_contact,
    "phone": show_phone,
    "show all": show_all,
}

EXIT_COMMANDS = ("good bye", "close", "exit")


def parse_input(text):
    lower = text.lower()
    for command in list(COMMANDS) + list(EXIT_COMMANDS):
        if lower == command or lower.startswith(command + " "):
            return command, text[len(command):].split()
    return None, []


def main():
    while True:
        text = input(">>> ").strip()
        command, args = parse_input(text)

        if command in EXIT_COMMANDS:
            print("Good bye!")
            break
        if command is None:
            print("Unknown command")
            continue

        print(COMMANDS[command](*args))


if __name__ == "__main__":
    main()
