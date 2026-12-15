"""
SPREE LODGE HOTEL BOOKING SYSTEM
A menu-driven program for a small Berlin hotel's front desk:
manage rooms, register guests, make and cancel bookings, and
produce revenue reports. All data is saved to CSV files.

Author: Nitin Bhagat - Student ID: GH1057612
Python Programming, Gisma University of Applied Sciences (December 2026)

Run with:  python main.py
"""

import os

from hotel_system import utils
from hotel_system import file_handler as fh
from hotel_system.models import Hotel
from hotel_system.exceptions import HotelError, InvalidGuestDataException

HOTEL_NAME = "Spree Lodge Berlin"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORT_PATH = os.path.join(BASE_DIR, "reports", "hotel_report.txt")


def show_all_rooms(hotel):
    """Option 1: list every room in the hotel."""
    utils.print_heading("All rooms")
    for room in sorted(hotel.rooms.values(), key=lambda r: r.number):
        print(room)


def search_available_rooms(hotel):
    """Option 2: show rooms that are free for the chosen dates."""
    utils.print_heading("Search available rooms")
    check_in, check_out = utils.get_stay_dates()
    room_type = utils.get_room_type()
    rooms = hotel.get_available_rooms(check_in, check_out, room_type)
    nights = (check_out - check_in).days
    if not rooms:
        print("Sorry, no rooms are available for those dates.")
        return
    print(f"\n{len(rooms)} room(s) free for {nights} night(s):")
    for room in rooms:
        print(f"{room} | total EUR {room.calculate_cost(nights):.2f}")


def register_guest(hotel):
    """Option 3: register a new guest (input is validated by Guest)."""
    utils.print_heading("Register a new guest")
    while True:
        name = utils.get_text("Full name: ")
        email = utils.get_text("Email: ")
        phone = utils.get_text("Phone: ")
        try:
            guest = hotel.register_guest(name, email, phone)
            break
        except InvalidGuestDataException as error:
            print(f"{error} Please enter the details again.")
    fh.save_hotel(hotel, DATA_DIR)
    print(f"Guest saved: {guest}")


def make_booking(hotel):
    """Option 4: book a room for an existing guest."""
    utils.print_heading("Make a booking")
    guest = hotel.find_guest(utils.get_text("Guest ID (e.g. G001): "))
    print(f"Booking for {guest.name}")
    check_in, check_out = utils.get_stay_dates()
    rooms = hotel.get_available_rooms(check_in, check_out)
    if not rooms:
        print("Sorry, no rooms are available for those dates.")
        return
    print("Available rooms:")
    for room in rooms:
        print(room)
    free_numbers = [room.number for room in rooms]
    room_number = utils.get_int("Room number: ")
    while room_number not in free_numbers:
        print(f"Room {room_number} is not in the list above.")
        room_number = utils.get_int("Room number: ")
    booking = hotel.make_booking(guest.guest_id, room_number,
                                 check_in, check_out)
    fh.save_hotel(hotel, DATA_DIR)
    print(f"Booking confirmed!\n{booking}")


def show_guest_bookings(hotel):
    """Option 5: list all bookings for one guest."""
    utils.print_heading("Guest bookings")
    guest_id = utils.get_text("Guest ID: ")
    bookings = hotel.get_guest_bookings(guest_id)
    if not bookings:
        print("This guest has no bookings yet.")
    for booking in bookings:
        print(booking)


def cancel_booking(hotel):
    """Option 6: cancel a booking after asking for confirmation."""
    utils.print_heading("Cancel a booking")
    booking_id = utils.get_text("Booking ID (e.g. B001): ")
    if utils.confirm(f"Really cancel {booking_id.upper()}?"):
        booking = hotel.cancel_booking(booking_id)
        fh.save_hotel(hotel, DATA_DIR)
        print(f"Cancelled: {booking}")
    else:
        print("Nothing was changed.")


def show_all_bookings(hotel):
    """Option 7: list all bookings, ordered by check-in date."""
    utils.print_heading("All bookings")
    if not hotel.bookings:
        print("There are no bookings yet.")
    for booking in sorted(hotel.bookings, key=lambda b: b.check_in):
        print(booking)


def show_report(hotel):
    """Option 8: print the hotel report and export it to a text file."""
    utils.print_heading("Hotel report")
    report = hotel.generate_report()
    print(f"Active bookings: {report['active_bookings']} "
          f"({report['cancelled_bookings']} cancelled)")
    print(f"Nights booked:   {report['nights_booked']}")
    for room_type, revenue in report["revenue_by_type"].items():
        print(f"  {room_type:<8} EUR {revenue:>10.2f}")
    print(f"  {'TOTAL':<8} EUR {report['total_revenue']:>10.2f}")
    if utils.confirm("Export this report to a text file?"):
        try:
            os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
            fh.export_report(report, hotel.name, REPORT_PATH)
            print(f"Report saved to {REPORT_PATH}")
        except OSError as error:
            print(f"Could not write the report: {error}")


def main():
    """Load the data, then run the menu loop until the user exits."""
    hotel = Hotel(HOTEL_NAME)
    skipped = fh.load_hotel(hotel, DATA_DIR)
    print(f"\nWelcome to the {HOTEL_NAME} booking system!")
    print(hotel)
    if skipped:
        print(f"({skipped} broken data row(s) were skipped.)")

    running = True
    while running:
        utils.display_menu(hotel.name)
        choice = utils.get_menu_choice()
        try:
            match choice:
                case 1:
                    show_all_rooms(hotel)
                case 2:
                    search_available_rooms(hotel)
                case 3:
                    register_guest(hotel)
                case 4:
                    make_booking(hotel)
                case 5:
                    show_guest_bookings(hotel)
                case 6:
                    cancel_booking(hotel)
                case 7:
                    show_all_bookings(hotel)
                case 8:
                    show_report(hotel)
                case 9:
                    fh.save_hotel(hotel, DATA_DIR)
                    print(f"\nData saved. Goodbye from {HOTEL_NAME}!\n")
                    running = False
        except HotelError as error:
            # Any hotel-specific problem: show the message, keep running
            print(f"\nError: {error}")
        except ValueError as error:
            print(f"\nError: {error}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C / Ctrl+D: exit cleanly instead of showing a traceback.
        # Every change is already saved the moment it is made.
        print("\n\nProgram stopped. Your data was already saved.")
