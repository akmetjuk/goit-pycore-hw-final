from collections import UserDict
from datetime import datetime, timedelta
from colorama import init, Fore
import re
import pickle
from enum import Enum


def normalize_phone(phone_number: str) -> str:
    """Нормалізувати номер телефону та додати префікс +38.

    Args:
        phone_number: Телефонний номер з будь-якими символами

    Returns:
        Нормалізований номер у форматі +38XXXXXXXXXX

    Raises:
        ValueError: Якщо не вдалося виділити 10-значний номер
    """
    pattern: str = r'\d+'
    ph: str = ''.join(re.findall(pattern, phone_number))
    if len(ph) == 9:
        ph = '380' + ph
    if len(ph) == 10 and ph.startswith('0'):
        ph = '38' + ph
    if len(ph) != 12:
        raise ValueError(f'unable to extract phone number => {phone_number}')
    return f"+{ph}"


class SortedKey(Enum):
    NAME = 1
    BIRTHDAY = 2
    TAG = 3


class Field:
    def __init__(self, value: str):
        self.value = value

    def __str__(self) -> str:
        return str(self.value)


class Name(Field):
    def __str__(self) -> str:
        init(autoreset=True)
        return f"{Fore.BLUE}{self.value}{Fore.RESET}"


class Birthday(Field):
    def __init__(self, value: str):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y")
        except ValueError:
            raise ValueError(f"Invalid date format ({value}). Use DD.MM.YYYY")

    def __str__(self) -> str:
        init(autoreset=True)
        return f"birthday: {Fore.YELLOW}{self.value.strftime('%d.%m.%Y')}{Fore.RESET}"


class Phone(Field):
    def __init__(self, value: str):
        super().__init__(normalize_phone(value))

    def change_phone(self, value: str):
        self.value = normalize_phone(value)


class Adderss(Field):
    def __init__(self, value: str):
        super().__init__(value)

    def __str__(self) -> str:
        init(autoreset=True)
        return f"address: {Fore.CYAN}{self.value}{Fore.RESET}"


class Record:
    def __init__(self, name: str):
        self.name: Name = Name(name)
        self.phones: list[Phone] = []
        self.address: Adderss = None
        self.birthday: Birthday = None
        self._notes: str = None
        self._tags: set[str] = set()

    def __str__(self) -> str:
        init(autoreset=True)
        repres: str = f"Contact name: {self.name}"
        if self.phones:
            phones: str = '; '.join(p.value for p in self.phones).strip()
            if len(phones) > 1:
                repres += f", phones: {Fore.GREEN}{phones}{Fore.RESET}"
        if self.address:
            repres += f", {self.address}"
        if self.birthday:
            repres += f", {self.birthday}"
        if self.notes:
            repres += f", notes: {Fore.MAGENTA}{self._notes}{Fore.RESET}"
        if self.tags:
            tags: str = '; '.join(self._tags).strip()
            repres += f", tags: {Fore.CYAN}{tags}{Fore.RESET}"
        return repres

    @property
    def tags(self) -> list[str]:
        return list(self._tags)

    @property
    def notes(self) -> str:
        return self._notes

    def add_tag(self, tag: str) -> bool:
        """Додає тег до запису, якщо такого тегу ще немає.
        Args:
            tag: Тег для додавання
        Returns:
            True, якщо тег було додано, False, якщо тег вже існує або порожній
        """
        tag = tag.lower().strip()
        if not tag.isalnum():
            return False
        if tag and tag not in self._tags:
            self._tags.add(tag)
            self._tags = set(sorted(self._tags))
            return True
        return False

    def remove_tag(self, tag: str) -> bool:
        """Видаляє тег з запису.
        Args:
            tag: Тег для видалення
        Returns:
            True, якщо тег було видалено, False, якщо тег не існує або порожній"""
        tag = tag.strip()
        if tag in self._tags:
            self._tags.remove(tag)
            return True
        return False

    def update_address(self, address: str) -> bool:
        """Додає або змінює адресу для запису.
        Args:
            address: Адреса для додавання або зміни
        Returns:
            True, якщо адресу було додано або змінено, False, якщо адреса порожня"""
        if not self.address:
            self.address = Adderss(address)
            return True
        return False

    def find_phone(self, phone: str) -> Phone | None:
        """
        Пошук телефону в записі.
        Args:
            phone: Номер телефону для пошуку
        Returns:
            Знайдений об'єкт Phone або None, якщо не знайдено
        """
        try:
            phone: str = normalize_phone(phone)
            for p in self.phones:
                if p.value == phone:
                    return p
        except:
            return None

    def add_phone(self, phone: str) -> bool:
        """
        Додайте новий номер телефону до запису, якщо такого номеру не ще немає.
        Args:
            phone: Номер телефону для додавання
        Returns:
            True, якщо номер було додано, False, якщо номер вже існує
        """
        try:
            if self.find_phone(phone) is None:
                self.phones.append(Phone(phone))
                return True
        except:
            return False

    def update_birthday(self, bday: str) -> bool:
        """Додає або змінює дату народження
        Args:
            bday: Дата у форматі 'DD.MM.YYYY'
        Raises:
            ValueError: Якщо формат дати невірний
        """
        try:
            birthday: Birthday = Birthday(bday)
            if birthday:
                if birthday.value:
                    self.birthday = birthday
                    return True
        except ValueError as e:
            raise ValueError(e)

    def change_notes(self, notes: str) -> bool:
        """Додає або змінює нотатки для контакту.
        Args:
            notes: Текст нотаток для контакту (до 255 символів)
        """
        self._notes = notes[:255].strip()
        return True

    def edit_phone(self, current_phone: str, new_phone: str) -> bool:
        """"
        Змінити існуючий номер телефону на новий.
        Args:
            current_phone: Поточний номер телефону для заміни
            new_phone: Новий номер телефону
        """
        try:
            p = self.find_phone(current_phone)
            if p:
                p.change_phone(new_phone)
                return True
        except:
            pass

    def remove_phone(self, phone: str) -> bool:
        """Видаляє номер телефону з запису.
        Args:
            phone: Номер телефону для видалення
        Returns:
            True, якщо номер було видалено, False, якщо номер не знайдено або невірний"""
        try:
            self.phones.remove(self.find_phone(phone))
            return True
        except:
            pass


class AddressBook(UserDict):
    def __init__(self):
        super().__init__()
        self._version: int = 1
        self._ischanged = False
        self._filename: str = None

    def __str__(self) -> str:
        init(autoreset=True)
        if not self.data:
            return "Address book is empty."
        repres: str = f"Address book with {Fore.BLUE}{len(self.data)}{Fore.RESET} records."
        if hasattr(self, '_version'):
            repres += f"\n{' ' * 4}- Current version: {Fore.RED}{self._version}{Fore.RESET}"
        if self._filename:
            repres += f"\n{' ' * 4}- Address book is loaded from file {Fore.GREEN}{self._filename}{Fore.RESET}"
        return repres

    @property
    def ischanged(self) -> bool:
        return self._ischanged

    @property
    def version(self) -> int:
        return self._version

    @property
    def isloaded(self) -> bool:
        return self._filename

    @property
    def filename(self) -> str:
        return self._filename

    def save_data(self, filename: str) -> bool:
        """Зберегти адресну книгу у файл.
        Args:
            filename: Шлях до файлу для збереження
        Returns:
            True, якщо збереження вдалося, False, якщо не вдалося або немає змін"""
        if not self.data or not self._ischanged:
            return False
        if not filename:
            if self._filename:
                filename = self._filename
            else:
                raise ValueError("Filename is not specified.")

        self._version += 1
        self._ischanged = False
        with open(filename, "wb") as f:
            pickle.dump(self, f)
        return True

    @classmethod
    def load_data(cls, filename: str) -> 'AddressBook':
        """Завантажити з файлу або створити нову адресну книгу.
        Args:
            filename: Шлях до файлу для завантаження
        Returns:
            Завантажена адресна книга або нова, якщо файл не знайдено
        Raises:
            ValueError якщо файл не вказаний або не знайдено або виникли проблеми з читанням файлу
        """
        if not filename:
            raise ValueError("Filename is not specified.")
        try:
            with open(filename, "rb") as f:
                book = pickle.load(f)
                book._filename = filename
                book._ischanged = False
                return book
        except FileNotFoundError:
            return AddressBook()  # Повернення нової адресної книги, якщо файл не знайдено

    def get_upcoming_birthdays(self, days: int = 7) -> list[Record]:
        """Отримати список користувачів з днями народження на наступному тижні.
        Args:
            days: Кількість днів для перевірки (за замовчуванням 7) від 1 до 365
        Returns:
            Перелік співробітників для привітання
        """
        if not self.data:
            return []
        if days < 0:
            raise ValueError("Days must be a non-negative integer.")
        if days == 0:
            return []
        if days > 365:
            raise ValueError("Days must be less than or equal to 365.")
        today: datetime = datetime.today().date()

        upcoming = list()
        for record in self.data.values():
            if not record.birthday:
                continue
            birthday: datetime = record.birthday.value.replace(year=today.year).date()

            # Якщо день народження вже минув цього року, розглядаємо наступний рік
            if birthday < today:
                birthday = birthday.replace(year=birthday.year + 1)

            days_between: int = birthday.toordinal() - today.toordinal()
            # Розглядаємо дні народження на наступні days днів
            if days_between > days:
                continue

            # Якщо день народження на вихідний, переносимо на понеділок
            weekday: int = birthday.weekday()
            if weekday > 4:
                birthday = birthday + timedelta(days=(7 - weekday))

            upcoming.append(record)
        return upcoming

    def sorted_by(self, key: SortedKey) -> list[Record]:
        """Отримати список контактів, відсортованих за вказаним ключем.
        Args:
            key: Ключ для сортування ('name', 'birthday', 'tags')
        Returns:
            Список записів, відсортованих за вказаним ключем
        """
        if not self.data:
            return []
        if key == SortedKey.NAME:
            sortedkey = lambda record: record.name.value.lower()
        elif key == SortedKey.BIRTHDAY:
            sortedkey = lambda record: record.birthday.value if record.birthday else datetime.max
        elif key == SortedKey.TAG:
            sortedkey = lambda record: sorted(record.tags)
        else:
            raise ValueError(f"Invalid sort key '{key}'. Valid keys are {list((e.name.upper() for e in SortedKey))}.")
        return sorted(self.data.values(), key=sortedkey)

    def find_contacts_by_notes(self, keyword: str) -> list[Record]:
        """Знаходить контакти, які містять певне ключове слово в нотатках.
        Args:
            keyword: Ключове слово для пошуку в нотатках
        Returns:
            Список записів, які містять ключове слово в нотатках
        """
        if not self.data:
            return []
        keyword = keyword.strip().lower()
        return [record for record in self.data.values() if record.notes and keyword in record.notes.lower()]

    def find_contacts_by_tag(self, tag: str) -> list[Record]:
        """Знаходить контакти, які містять певний тег.
        Args:
            tag: Тег для пошуку в контактах
        Raises:
            ValueError: Якщо тег не є алфавітно-цифровим або містить пробіли
        Returns:
            Список записів, які містять тег"""
        if not self.data:
            return []
        tag = tag.strip().lower()
        if not tag.isalnum():
            raise ValueError("Invalid tag. Tags must be alphanumeric and cannot contain spaces.")

        return [record for record in self.data.values() if tag in record.tags]

    def add_record(self, record: Record) -> bool:
        """Додайте запис до адресної книги.
        Args:
            record: Об'єкт Record для додавання
        Raises:
            IndexError: Якщо контакт з таким ім'ям вже існує
        Returns:
            True, якщо запис було додано, False, якщо запис не було додано через помилку або порожнє ім'я
        """
        n: str = str.lower(record.name.value).strip()
        if self.find(n):
            raise IndexError(f"Contact '{record.name.value}' already exists.")
        self.data[n] = record
        self._ischanged = True
        return True

    def find(self, name: str) -> Record | None:
        """
        Знаходить запис за ім'ям.
        Args:
            name: Ім'я контакту для пошуку
        Returns:
            Знайдений об'єкт Record або None, якщо не знайдено
        """
        return self.data.get(str.lower(name).strip())

    def change_phone(self, name: str, new_phone: str, current_phone: str = None) -> bool:
        """Змінює номер телефону для існуючого контакту.
        Args:
            name: Ім'я контакту для зміни
            new_phone: Новий номер телефону
            current_phone: Поточний номер телефону для заміни
        Raises:
            KeyError: Якщо контакт з таким ім'ям не знайдено
            ValueError: Якщо поточний номер телефону не знайдено в записі контакту
        """
        record: Record = self.find(name)
        if not record:
            raise KeyError(f"Contact '{name}' not found.")
        if current_phone:
            if not record.find_phone(current_phone):
                raise ValueError(f"Phone '{current_phone}' not found for contact '{name}'.")
            if record.edit_phone(current_phone, new_phone):
                self._ischanged = True
                return True
        else:
            if record.add_phone(new_phone):
                self._ischanged = True
                return True
        return False

    def change_notes(self, name: str, notes: str) -> bool:
        """Додає або змінює нотатки для існуючого контакту.
        Args:
            name: Ім'я контакту для зміни
            notes: Текст нотаток для контакту (до 255 символів)
        Raises:
            KeyError: Якщо контакт з таким ім'ям не знайдено
        Returns:
            True, якщо нотатки було додано або змінено, False, якщо нотатки порожні
        """
        record: Record = self.find(name)
        if not record:
            raise KeyError(f"Contact '{name}' not found.")
        if record.change_notes(notes):
            self._ischanged = True
            return True

    def update_address(self, name: str, address: str) -> bool:
        """Додає або змінює адресу для існуючого контакту.
        Args:
            name: Ім'я контакту для зміни
            address: Нова адреса контакту
        Raises:
            KeyError: Якщо контакт з таким ім'ям не знайдено
        Returns:
            True, якщо адресу було додано або змінено, False, якщо адреса порожня
        """
        record: Record = self.find(name)
        if not record:
            raise KeyError(f"Contact '{name}' not found.")
        if record.update_address(address):
            self._ischanged = True
            return True
        return False

    def update_birthday(self, name: str, birthday: str):
        """Додає або змінює дату народження для існуючого контакту.
        Args:
            name: Ім'я контакту для зміни
            birthday: Нова дата народження у форматі 'DD.MM.YYYY'
        Raises:
            KeyError: Якщо контакт з таким ім'ям не знайдено
            ValueError: Якщо формат дати невірний
        Returns:
            True, якщо дату народження було додано або змінено, False, якщо дата народження порожня або невірна
        """
        record: Record = self.find(name)
        if not record:
            raise KeyError(f"Contact '{name}' not found.")
        if record.update_birthday(birthday):
            self._ischanged = True
            return True
        return False

    def delete(self, name: str) -> str:
        """Видаляє запис з адресної книги за ім'ям.
        Args:
            name: Ім'я контакту для видалення
        Raises:
            KeyError: Якщо контакт з таким ім'ям не знайдено
        Returns:
            Ім'я видаленого контакту
        """
        name = str.lower(name).strip()
        if name not in self.data:
            raise KeyError(f"Contact '{name}' not found.")
        contact = self.data.pop(name)
        if contact.name:
            self._ischanged = True
            return contact.name.value
        return None
