from datetime import datetime


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    def __init__(self, value):
        if not value or not str(value).strip():
            raise ValueError("Name cannot be empty")
        super().__init__(str(value).strip())


class Birthday(Field):
    def __init__(self, value):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y").date()
        except (ValueError, TypeError):
            raise ValueError("Invalid date format. Use DD.MM.YYYY")

    def __str__(self):
        return self.value.strftime("%d.%m.%Y")


class Phone(Field):
    @staticmethod
    def _normalize(value):
        return "".join(c for c in str(value) if c.isdigit())

    def __init__(self, value):
        digits = self._normalize(value)
        if len(digits) != 10:
            raise ValueError("Phone number must contain exactly 10 digits")
        self._value = digits

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, val):
        digits = self._normalize(val)
        if len(digits) != 10:
            raise ValueError("Phone number must contain exactly 10 digits")
        self._value = digits

    def __str__(self):
        return str(self.value)


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_birthday(self, value):
        self.birthday = Birthday(value)

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):
        phone_obj = self.find_phone(phone)
        if phone_obj is None:
            raise ValueError(f"Phone {phone} not found in record")
        self.phones.remove(phone_obj)

    def edit_phone(self, old_phone, new_phone):
        phone_obj = self.find_phone(old_phone)
        if phone_obj is None:
            raise ValueError(f"Phone {old_phone} not found in record")
        index = self.phones.index(phone_obj)
        self.phones[index] = Phone(new_phone)

    def find_phone(self, phone):
        normalized = Phone._normalize(phone)
        if len(normalized) != 10:
            return None
        for p in self.phones:
            if p.value == normalized:
                return p
        return None

    def __str__(self):
        parts = [f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}"]
        if self.birthday:
            parts.append(f"birthday: {self.birthday}")
        return ", ".join(parts)
