"""
Menu display and user-input helpers.

Each get_... function keeps asking until the user types something
valid, so bad input never crashes the program.
"""

from hotel_system.models import parse_date, ROOM_TYPES
from hotel_system.exceptions import InvalidDateException

MENU_OPTIONS = (
    "View all rooms",
    "Search available rooms",
    "Register a new guest",
    "Make a booking",
    "View a guest's bookings",
    "Cancel a booking",
    "View all bookings",
    "Hotel report",
    "Exit",
)


def display_menu(hotel_name):
    """Print the main menu with numbered options."""
    print(f"\n===== {hotel_name.upper()} - MAIN MENU =====")
    for number, option in enumerate(MENU_OPTIONS, start=1):
        print(f"{number}. {option}")


def print_heading(title):
    """Print a section heading underlined with dashes."""
    print(f"\n{title}\n{'-' * len(title)}")


def get_menu_choice():
    """Ask for a menu option and return it as an int in the valid range."""
    return get_int(f"Choose an option (1-{len(MENU_OPTIONS)}): ",
                   1, len(MENU_OPTIONS))


def get_int(prompt, minimum=None, maximum=None):
    """Ask until the user enters a whole number within the limits."""
    while True:
        text = input(prompt).strip()
        try:
            number = int(text)
        except ValueError:
            print(f"'{text}' is not a whole number. Please try again.")
            continue
        if minimum is not None and number < minimum:
            print(f"Please enter a number of at least {minimum}.")
        elif maximum is not None and number > maximum:
            print(f"Please enter a number no larger than {maximum}.")
        else:
            return number


def get_text(prompt):
    """Ask until the user enters some non-empty text."""
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print("This field cannot be empty.")


def get_date(prompt):
    """Ask until the user enters a valid dd.mm.yyyy date; return a date."""
    while True:
        try:
            return parse_date(input(prompt))
        except InvalidDateException as error:
            print(error)


def get_stay_dates():
    """Ask for check-in and check-out dates; check-out must be later."""
    while True:
        check_in = get_date("Check-in date (dd.mm.yyyy): ")
        check_out = get_date("Check-out date (dd.mm.yyyy): ")
        if check_out > check_in:
            return check_in, check_out
        print("Check-out must be after check-in. Please enter both again.")


def get_room_type():
    """Let the user pick a room type, or press Enter for any type."""
    options = ", ".join(ROOM_TYPES)
    while True:
        text = input(f"Room type ({options}) or Enter for any: ").strip()
        if text == "":
            return None
        if text.capitalize() in ROOM_TYPES:
            return text.capitalize()
        print(f"'{text}' is not a room type.")


def confirm(prompt):
    """Ask a yes/no question and return True for yes."""
    while True:
        answer = input(f"{prompt} (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please answer y or n.")
