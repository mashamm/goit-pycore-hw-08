from collections import UserDict
from datetime import datetime, timedelta

from models import Record


class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        if name in self.data:
            del self.data[name]

    def get_upcoming_birthdays(self):
        today = datetime.now().date()
        end_date = today + timedelta(days=7)
        result = []

        for record in self.data.values():
            if record.birthday is None:
                continue

            bday = record.birthday.value
            this_year_bday = bday.replace(year=today.year)

            if this_year_bday < today:
                this_year_bday = bday.replace(year=today.year + 1)

            if today <= this_year_bday <= end_date:
                result.append({
                    "name": record.name.value,
                    "congratulation_date": this_year_bday.strftime("%d.%m.%Y"),
                })

        return result
