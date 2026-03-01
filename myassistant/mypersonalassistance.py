import re

from . import abook
import pathlib

__commands__ = ["hello", "info", "all",
                "add", "delete",
                "find",
                "sorted-by",
                "change", "phone", 
                "tag-add", "tag-remove", "tag-find",
                "notes-change", "notes-find",
                "add-birthday", "show-birthday", "birthdays", 
                "address-change",
                "help", "close", "exit"]


def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return f"ValueError: {e}"
        except KeyError as e:
            return f"Key error: {e}"
        except IndexError:
            return "Enter the argument for the command"
    return inner


@input_error
def add_contact(args: list[str], contacts: abook.AddressBook) -> str:
    if len(args) < 1:
        raise IndexError("Invalid number of arguments. Expecting at least NAME. You also can add PHONE.")
    name: str = args[0]
    phone: str = None
    if len(args) > 1:
        phone = args[1]
    if contacts.find(name):
        if phone:
            contacts.change_phone(name, phone)
    else:
        new_record = abook.Record(name)
        if phone:
            new_record.add_phone(phone)
        contacts.add_record(new_record)
    return f"Contact '{name}' updated with phone '{phone}'." if phone else f"Contact '{name}' added without phone."


@input_error
def change_contact(args: list[str], contacts: abook.AddressBook) -> str:
    if len(args) < 1:
        raise ValueError("Invalid number of arguments. Expecting NAME and PHONE.")
    name, phone = args
    record: abook.Record = contacts.find(name)
    if not record:
        raise KeyError(f"Contact '{name}' not found.")
    try:
        contacts.change_phone(name, phone, record.phones[0].value if record.phones else None)
    except ValueError as e:
        raise ValueError(f"Invalid phone number: {phone}. Error: {e}")
    return f"Contact '{name}' updated with new phone '{phone}'."


@input_error
def delete_contact(args: list[str], contacts: abook.AddressBook) -> str:
    if len(args) != 1:
        raise ValueError("Invalid number of arguments. Expecting NAME.")
    name: str = args[0]
    if not contacts.find(name):
        raise KeyError(f"Contact '{name}' not found.")
    
    return f"Contact '{contacts.delete(name)}' deleted successfully."

@input_error
def show_phone(args: list[str], contacts: abook.AddressBook) -> str:
    if len(args) != 1:
        raise IndexError("Invalid number of arguments. Expecting NAME.")
    name: str = args[0]
    if not contacts:
        raise ValueError("Contacts not found.")
    record: abook.Record = contacts.find(name)
    if not record:
        raise KeyError(f"Contact '{name}' not found.")
    return record


def show_all(contacts: abook.AddressBook) -> str:
    if not contacts.data:
        return "No contacts found."
    return "\n".join(f"{record}" for record in contacts.data.values())


@input_error
def add_birthday(args: list[str], contacts: abook.AddressBook) -> str:
    if len(args) != 2:
        raise IndexError("Invalid number of arguments. Expecting NAME and BIRTHDAY.")
    name, birthday = args
    if not contacts.find(name):
        raise KeyError(f"Contact '{name}' not found.")
    try:
        contacts.update_birthday(name, birthday)
    except ValueError as e:
        raise ValueError(e)
    return f"Contact '{name}' updated with birthday '{birthday}'."


@input_error
def show_birthday(args: list[str], contacts: abook.AddressBook) -> str:
    if len(args) != 1:
        raise IndexError("Invalid number of arguments. Expecting NAME.")
    name: str = args[0]
    record: abook.Record = contacts.find(name)
    if not record:
        raise KeyError(f"Contact '{name}' not found.")
    if not record.birthday:
        raise ValueError(f"Contact '{name}' has no birthday.")
    return f"Contact '{name}' has birthday on {record.birthday.value.strftime('%d.%m.%Y')}."


@input_error
def birthdays(args: list[str], contacts: abook.AddressBook) -> str:
    if len(args) == 0:
        days = 7
    else:
        try:
            days = int(args[0])
        except ValueError:
            raise ValueError("Invalid number of days. Please provide a valid integer.")
    bdays: list[abook.Record] = contacts.get_upcoming_birthdays(days)
    if not bdays:
        return f"No upcoming birthdays next {days} days."
    return "\n".join(f"Contact '{record.name.value}' has birthday on {record.birthday.value.strftime('%d.%m.%Y')}." for record in bdays)


@input_error
def save_contacts(contacts: abook.AddressBook, filename: str) -> str:
    if not contacts.save_data(filename):
        return "No changes to save."
    return "Contacts saved successfully."


@input_error
def change_address(args: list[str], contacts: abook.AddressBook) -> str:
    if len(args) < 2:
        raise IndexError("Invalid number of arguments. Expecting NAME and ADDRESS.")
    name, address = args[0], " ".join(args[1:])
    record: abook.Record = contacts.find(name)
    if not record:
        raise KeyError(f"Contact '{name}' not found.")
    try:
        contacts.update_address(name, address)
    except ValueError as e:
        raise ValueError(e)
    return f"Contact '{record.name}' updated with new address '{record.address}'."


@input_error
def change_notes(args: list[str], contacts: abook.AddressBook) -> str:
    if len(args) < 1:
        raise IndexError("Invalid number of arguments. Expecting NAME and NOTES.")
    name: str = args[0]
    notes: str = None
    try:
        notes =  " ".join(args[1:])
    except:
        pass
    record: abook.Record = contacts.find(name)
    if not record:
        raise KeyError(f"Contact '{name}' not found.")
    try:
        contacts.change_notes(name, notes)
    except ValueError as e:
        raise ValueError(e)
    if notes:
        return f"Contact '{record.name}' updated with new notes '{notes}'."
    else:
        return f"Contact '{record.name}' notes cleared."

@input_error
def find_contact(args: list[str], contacts: abook.AddressBook) -> abook.Record:
    if len(args) != 1:
        raise IndexError("Invalid number of arguments. Expecting NAME.")
    name: str = args[0]
    record: abook.Record = contacts.find(name)
    if not record:
        raise KeyError(f"Contact '{name}' not found.")
    return record

@input_error
def find_notes(args: list[str], contacts: abook.AddressBook) -> str:    
    if len(args) != 1:
        raise IndexError("Invalid number of arguments. Expecting NOTES KEYWORD.")
    keyword: str = args[0]
    records: list[abook.Record] = contacts.find_contacts_by_notes(keyword)
    if not records:
        raise KeyError(f"No contacts found with notes containing '{keyword}'.")
    return f"Found {len(records)} contacts with notes containing '{keyword}':\n" + "\n".join(f"{record}" for record in records)

@input_error
def add_tag(args: list[str], contacts: abook.AddressBook) -> str:
    if len(args) < 2:
        raise IndexError("Invalid number of arguments. Expecting NAME and TAGS.")
    name: str = args[0]
    record: abook.Record = contacts.find(name)
    if not record:
        raise KeyError(f"Contact '{name}' not found.")
    tags: list[str] = args[1:]
    added_tags = []
    for tag in tags:
        if not tag.isalnum():
            return f"Invalid tag '{tag}'. Tags must be alphanumeric and cannot contain spaces."
        if record.add_tag(tag):
            added_tags.append(tag)
    if added_tags:
        return f"Tags {', '.join(added_tags)} added to contact '{name}'."
    else:
        return f"Tag '{tag}' already exists for contact '{name}' or is invalid."

@input_error
def remove_tag(args: list[str], contacts: abook.AddressBook) -> str:
    if len(args) < 2:
        raise IndexError("Invalid number of arguments. Expecting NAME and TAGS.")
    name: str = args[0]
    record: abook.Record = contacts.find(name)
    if not record:
        raise KeyError(f"Contact '{name}' not found.")
    tags: list[str] = args[1:]
    removed_tags = []
    for tag in tags:
        if record.remove_tag(tag):
            removed_tags.append(tag)
    if removed_tags:
        return f"Tags {', '.join(removed_tags)} removed from contact '{name}'."
    else:
        return f"Tag '{tag}' does not exist for contact '{name}' or is invalid."

@input_error
def find_tag(args: list[str], contacts: abook.AddressBook) -> str:
    if len(args) != 1:
        raise IndexError("Invalid number of arguments. Expecting TAG.")
    tag: str = args[0]
    records: list[abook.Record] = contacts.find_contacts_by_tag(tag)
    if not records:
        raise KeyError(f"No contacts found with tag '{tag}'.")
    return f"Found {len(records)} contacts with tag '{tag}':\n" + "\n".join(f"{record}" for record in records)

@input_error
def sorted_by(args: list[str], contacts: abook.AddressBook) -> str:
    key = args[0]    
    try:
        sorted_key = abook.SortedKey[key.upper()]
    except KeyError as e:
        raise ValueError(e)
    records: list[abook.Record] = contacts.sorted_by(sorted_key)
    if not records:
        return "No contacts found."
    return f"Contacts sorted by '{sorted_key.name.upper()}':\n" + "\n".join(f"{record}" for record in records)

def parse_input(user_input: str) -> tuple[str, ...]:
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    if cmd not in __commands__:
        raise ValueError(f"Invalid command. Use the following commands: {', '.join(__commands__)}")
    return cmd, *args


def main():
    current_dir = pathlib.Path(__file__).parent
    adressbook_path: str = str(current_dir / "addressbook.pkl")

    contacts = abook.AddressBook.load_data(adressbook_path)  # Завантаження адресної книги при запуску програми
    print("Welcome to the assistant bot!")
    while True:
        user_input = input("Enter a command: ")

        try:
            command, *args = parse_input(user_input)
        except ValueError as e:
            print(e)
            continue

        if command in ["close", "exit"]:
            print(save_contacts(contacts, adressbook_path))  # Збереження адресної книги перед виходом
            print("Good bye!")
            break
        elif command == "hello":
            print("How can I help you?")
        elif command == "find":
            print(find_contact(args, contacts))
        elif command == "notes-find":
            print(find_notes(args, contacts))
        elif command == "sorted-by":
            print(sorted_by(args, contacts))
        elif command == "tag-add":
            print(add_tag(args, contacts))
        elif command == "tag-remove":
            print(remove_tag(args, contacts))
        elif command == "tag-find":
            print(find_tag(args, contacts))
        elif command == "add":
            print(add_contact(args, contacts))
        elif command == "change":
            print(change_contact(args, contacts))
        elif command == "delete":
            print(delete_contact(args, contacts))
        elif command == "phone":
            print(show_phone(args, contacts))
        elif command == "all":
            print(show_all(contacts))
        elif command == "add-birthday":
            print(add_birthday(args, contacts))
        elif command == "show-birthday":
            print(show_birthday(args, contacts))
        elif command == "birthdays":
            print(birthdays(args, contacts))
        elif command == "address-change":
            print(change_address(args, contacts))
        elif command == "notes-change":
            print(change_notes(args, contacts))
        elif command == "info":
            print(contacts)
        elif command == "help":
            print(f"Use the following commands: {', '.join(__commands__)}")


if __name__ == "__main__":
    main()
