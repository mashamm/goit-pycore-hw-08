"""
Завдання 8: Збереження та відновлення AddressBook на диск.

Консольний бот-помічник з підтримкою збереження стану адресної книги
за допомогою pickle. Дані зберігаються при виході та відновлюються при запуску.
"""

import pickle
from typing import Callable, Optional, Union

from address_book import AddressBook
from models import Record

# Сентинель для виходу з циклу
_EXIT_SENTINEL = object()

# Файл для збереження адресної книги
_ADDRESSBOOK_FILE = "addressbook.pkl"


def save_data(book: AddressBook, filename: str = _ADDRESSBOOK_FILE) -> None:
    """Зберігає адресну книгу у файл за допомогою pickle."""
    with open(filename, "wb") as f:
        pickle.dump(book, f)


def load_data(filename: str = _ADDRESSBOOK_FILE) -> AddressBook:
    """Завантажує адресну книгу з файлу. Повертає нову книгу, якщо файл не знайдено."""
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return AddressBook()


def input_error(func: Callable) -> Callable:
    """
    Декоратор для обробки помилок введення користувача.

    Обробляє KeyError, ValueError, IndexError та повертає відповідне
    повідомлення замість завершення програми.
    """

    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            msg = str(e)
            if "10 digits" in msg:
                return "Phone number must contain exactly 10 digits."
            if "Invalid date format" in msg:
                return "Invalid date format. Use DD.MM.YYYY"
            if "cannot be empty" in msg.lower():
                return "Name cannot be empty."
            if "not found" in msg.lower():
                return msg
            return "Give me name and phone please."
        except KeyError:
            return "Contact not found."
        except IndexError:
            return "Enter the argument for the command"

    return inner


def parse_input(user_input: str) -> tuple[str, list[str]]:
    """
    Розбирає введений рядок на команду та аргументи.
    """
    parts = user_input.strip().split()
    if not parts:
        return "", []
    cmd = parts[0].lower()
    args = parts[1:] if len(parts) > 1 else []
    return cmd, args


def _parse_name_phone(args: list[str]) -> tuple[str, str]:
    """Останній аргумент — телефон, решта — ім'я (підтримка пробілів)."""
    if len(args) < 2:
        raise IndexError
    name = " ".join(args[:-1]).strip()
    if not name:
        raise IndexError
    return name, args[-1]


def _parse_name_date(args: list[str]) -> tuple[str, str]:
    """Останній аргумент — дата, решта — ім'я."""
    if len(args) < 2:
        raise IndexError
    name = " ".join(args[:-1]).strip()
    if not name:
        raise IndexError
    return name, args[-1]


def _parse_name(args: list[str]) -> str:
    """Усі аргументи — ім'я (підтримка пробілів)."""
    if len(args) < 1:
        raise IndexError
    return " ".join(args).strip()


def _parse_change(args: list[str]) -> tuple[str, Optional[str], str]:
    """name, old_phone (або None), new_phone."""
    if len(args) < 2:
        raise IndexError
    if len(args) == 2:
        return args[0], None, args[1]
    if len(args) == 3:
        return args[0], args[1], args[2]
    name = " ".join(args[:-2]).strip()
    return name, args[-2], args[-1]


@input_error
def add_contact(args: list[str], book: AddressBook) -> str:
    """Додає новий контакт або телефон до існуючого."""
    name, phone = _parse_name_phone(args)
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    record.add_phone(phone)
    return message


@input_error
def change_contact(args: list[str], book: AddressBook) -> str:
    """Змінює номер контакту.
    change name new_phone — замінює (якщо 1 номер) або додає новий.
    change name old_phone new_phone — редагує конкретний номер."""
    name, old_phone, new_phone = _parse_change(args)
    record = book.find(name)
    if record is None:
        raise KeyError
    if old_phone is None:
        if len(record.phones) == 1:
            record.edit_phone(record.phones[0].value, new_phone)
        elif len(record.phones) == 0:
            record.add_phone(new_phone)
        else:
            return "Contact has multiple phones. Use: change name old_phone new_phone"
    else:
        record.edit_phone(old_phone, new_phone)
    return "Contact updated."


@input_error
def show_phone(args: list[str], book: AddressBook) -> str:
    """Показує номери за ім'ям."""
    name = _parse_name(args)
    record = book.find(name)
    if record is None:
        raise KeyError
    if not record.phones:
        return "No phones for this contact."
    return "; ".join(p.value for p in record.phones)


def show_all(book: AddressBook) -> str:
    """Повертає всі контакти."""
    if not book:
        return "No contacts saved."
    return "\n".join(str(record) for record in book.data.values())


@input_error
def add_birthday(args: list[str], book: AddressBook) -> str:
    """Додає день народження до контакту."""
    name, birthday_str = _parse_name_date(args)
    record = book.find(name)
    if record is None:
        raise KeyError
    record.add_birthday(birthday_str)
    return "Birthday added."


@input_error
def show_birthday(args: list[str], book: AddressBook) -> str:
    """Показує день народження контакту."""
    name = _parse_name(args)
    record = book.find(name)
    if record is None:
        raise KeyError
    if record.birthday is None:
        return "No birthday set for this contact."
    return str(record.birthday)


@input_error
def birthdays(args: list[str], book: AddressBook) -> str:
    """Повертає список контактів для привітання на наступному тижні."""
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No birthdays in the next week."
    lines = []
    for item in upcoming:
        lines.append(f"{item['name']}: {item['congratulation_date']}")
    return "\n".join(lines)


@input_error
def delete_contact(args: list[str], book: AddressBook) -> str:
    """Видаляє контакт за ім'ям."""
    name = _parse_name(args)
    if book.find(name) is None:
        raise KeyError
    book.delete(name)
    return "Contact deleted."


def _cmd_exit(*args, **kwargs) -> object:
    """Обробник виходу."""
    print("Good bye!")
    return _EXIT_SENTINEL


COMMAND_HANDLERS: dict[str, Callable[..., Union[str, object]]] = {
    "hello": lambda args, book: "How can I help you?",
    "add": add_contact,
    "change": change_contact,
    "phone": show_phone,
    "all": lambda args, book: show_all(book),
    "add-birthday": add_birthday,
    "show-birthday": show_birthday,
    "birthdays": birthdays,
    "delete": delete_contact,
    "close": _cmd_exit,
    "exit": _cmd_exit,
}


def main() -> None:
    """Головний цикл бота. Завантажує дані при запуску, зберігає при виході."""
    book = load_data()
    print("Welcome to the assistant bot!")

    try:
        while True:
            user_input = input("Enter a command: ")
            command, args = parse_input(user_input)

            handler = COMMAND_HANDLERS.get(command) if command else None
            if handler is None:
                if command:
                    print("Invalid command.")
                continue

            result = handler(args, book)
            if result is _EXIT_SENTINEL:
                break
            print(result)
    finally:
        save_data(book)


if __name__ == "__main__":
    main()
