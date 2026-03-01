from datetime import datetime, timedelta
import random
from myassistant import mypersonalassistance as MPA
from myassistant import abook
import pathlib


def random_birthday_next_7_days() -> str:
    today: datetime = datetime.today().date()

    # випадковий день у межах 0–6 днів вперед
    random_offset = random.randint(0, 6)
    target_date = today + timedelta(days=random_offset)

    # випадковий рік
    random_year = random.randint(1970, 2010)

    # формуємо datetime
    birthday = datetime(
        year=random_year,
        month=target_date.month,
        day=target_date.day,
    )

    return birthday.strftime("%d.%m.%Y")


def add_sample_contacts(book: abook.AddressBook):
    # Створення запису для John
    john_record: abook.Record = abook.Record("John")
    john_record.add_phone("0123456789")
    john_record.add_phone("0555555555")

    # Додавання запису John до адресної книги
    book.add_record(john_record)

    # Створення та додавання нового запису для Jane
    jane_record: abook.Record = abook.Record("Jane")
    jane_record.add_phone("0987654321")
    book.add_record(jane_record)

    # Створення та додавання нового запису для Taras
    taras_record: abook.Record = abook.Record("Taras")
    book.add_record(taras_record)

    # Виведення всіх записів у книзі
    for name, record in book.data.items():
        print(record)

    # Знаходження та редагування телефону для John
    john: abook.Record = book.find("John")
    john.edit_phone("0123456789", "0111222333")

    print(john)  # Виведення: Contact name: John, phones: 0111222333; 0555555555

    # Пошук конкретного телефону в записі John
    found_phone: abook.Phone = john.find_phone("0555555555")
    print(f"{john.name}: {found_phone}")  # Виведення: 0555555555

    book.update_birthday("John", random_birthday_next_7_days())
    book.update_birthday("Jane", random_birthday_next_7_days())

    # Виведення всіх записів у книзі, що залишилися після видалення
    for name, record in book.data.items():
        print(record)


if __name__ == "__main__":
    package_dir = pathlib.Path(MPA.__file__).parent
    adressbook_path: str = str(package_dir / "addressbook.pkl")

    isNeedtoUpdate: bool = False
    print(f"Trying to load address book from file {adressbook_path} ...")
    # Створення нової адресної книги
    book: abook.AddressBook = abook.AddressBook.load_data(adressbook_path)
    print("Address book loaded successfully.")
    print(book)  # Виведення вмісту адресної книги після завантаження
    if not book.isloaded:
        print("Address book is empty. Adding sample contacts...")
        add_sample_contacts(book)
        isNeedtoUpdate = True

    records: list[abook.Record] = book.get_upcoming_birthdays()
    if not records:
        print("No upcoming birthdays next 7 days.")
    else:
        print("Upcoming birthdays in next 7 days:")
        print("\n".join(f"Contact '{record.name}' has birthday on {record.birthday}." for record in records))

    # Видалення запису Jane
    if book.find("Jane"):
        book.delete("Jane")

    # Збереження адресної книги
    if isNeedtoUpdate:
        book.save_data(adressbook_path)

    print("\n--- Running Assistant Bot ---\n")
    assistant = MPA.main()
