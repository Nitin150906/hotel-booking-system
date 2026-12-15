"""
Tests for the hotel booking system.

Run with:  python test_hotel.py

Each test function checks one behaviour, including the error cases.
The tests use dates in 2030 so they never count as "in the past", and
they write files to a temporary folder so the real data/ files are
never touched.
"""

import os
import tempfile
from datetime import date

from hotel_system.models import Room, Guest, Booking, Hotel, parse_date
from hotel_system import file_handler as fh
from hotel_system.exceptions import (
    InvalidGuestDataException,
    InvalidDateException,
    RoomUnavailableException,
    NotFoundException,
)


def make_test_hotel():
    """Create a small hotel with two rooms and one guest for testing."""
    hotel = Hotel("Test Hotel")
    hotel.add_room(Room(101, "Single", 80))
    hotel.add_room(Room(201, "Suite", 200))
    hotel.register_guest("Test Guest", "test@example.com", "+49 151 1234567")
    return hotel


# ----- Room ---------------------------------------------------------------
def test_room_cost():
    """A room costs price per night times nights."""
    room = Room(101, "Single", 80)
    assert room.calculate_cost(3) == 240


def test_room_rejects_bad_price_and_type():
    """Negative prices and unknown room types are rejected."""
    for bad_args in [(101, "Single", -5), (101, "Penthouse", 80)]:
        try:
            Room(*bad_args)
            assert False, f"Room{bad_args} should have failed"
        except ValueError:
            pass


# ----- Guest --------------------------------------------------------------
def test_guest_valid():
    """A valid guest is created and the email is lower-cased."""
    guest = Guest("G001", "James O'Connor", "JAMES@Example.com",
                  "+44 7700 900123")
    assert guest.email == "james@example.com"      # stored in lower case


def test_guest_invalid_data():
    """Invalid names, emails and phone numbers are rejected."""
    bad_guests = [
        ("G001", "J", "a@b.com", "1234567"),         # name too short
        ("G001", "Jo3", "a@b.com", "1234567"),       # digit in name
        ("G001", "Jo Doe", "not-an-email", "1234567"),
        ("G001", "Jo Doe", "a@b.com", "12ab"),       # bad phone
    ]
    for args in bad_guests:
        try:
            Guest(*args)
            assert False, f"Guest{args} should have failed"
        except InvalidGuestDataException:
            pass


# ----- Dates and Booking --------------------------------------------------
def test_parse_date():
    """Valid dates parse; wrong formats and impossible dates fail."""
    assert parse_date("05.03.2030") == date(2030, 3, 5)
    for bad_text in ["2030-03-05", "31.02.2030", "hello"]:
        try:
            parse_date(bad_text)
            assert False, f"'{bad_text}' should have failed"
        except InvalidDateException:
            pass


def test_booking_nights_and_total():
    """Nights, total price and booking ID are correct."""
    hotel = make_test_hotel()
    booking = hotel.make_booking("G001", 201, date(2030, 5, 1),
                                 date(2030, 5, 4))
    assert booking.get_nights() == 3
    assert booking.calculate_total() == 600
    assert booking.booking_id == "B001"


def test_booking_checkout_before_checkin():
    """A booking cannot end before it starts."""
    room = Room(101, "Single", 80)
    guest = Guest("G001", "Jo Doe", "jo@example.com", "1234567")
    try:
        Booking("B001", guest, room, date(2030, 5, 4), date(2030, 5, 1))
        assert False, "check-out before check-in should fail"
    except InvalidDateException:
        pass


def test_double_booking_is_blocked():
    """An overlapping booking of the same room is refused."""
    hotel = make_test_hotel()
    hotel.make_booking("G001", 101, date(2030, 5, 1), date(2030, 5, 5))
    try:
        hotel.make_booking("G001", 101, date(2030, 5, 3), date(2030, 5, 7))
        assert False, "overlapping booking should fail"
    except RoomUnavailableException:
        pass


def test_checkout_day_can_be_rebooked():
    """A guest may check in on the previous check-out day."""
    hotel = make_test_hotel()
    hotel.make_booking("G001", 101, date(2030, 5, 1), date(2030, 5, 5))
    # A new guest may check in on the day the previous one checks out
    hotel.make_booking("G001", 101, date(2030, 5, 5), date(2030, 5, 6))
    assert len(hotel.bookings) == 2


def test_past_and_too_long_stays_rejected():
    """Past check-ins and stays over 30 nights fail."""
    hotel = make_test_hotel()
    cases = [(date(2020, 1, 1), date(2020, 1, 3)),     # in the past
             (date(2030, 1, 1), date(2030, 3, 1))]     # over 30 nights
    for check_in, check_out in cases:
        try:
            hotel.make_booking("G001", 101, check_in, check_out)
            assert False, "booking should have failed"
        except InvalidDateException:
            pass


def test_unknown_ids():
    """Unknown guest, room and booking IDs raise NotFoundException."""
    hotel = make_test_hotel()
    for action in [lambda: hotel.find_guest("G999"),
                   lambda: hotel.find_room(999),
                   lambda: hotel.cancel_booking("B999")]:
        try:
            action()
            assert False, "unknown ID should fail"
        except NotFoundException:
            pass


def test_cancel_frees_the_room():
    """Cancelling a booking makes the room available again."""
    hotel = make_test_hotel()
    booking = hotel.make_booking("G001", 101, date(2030, 5, 1),
                                 date(2030, 5, 5))
    hotel.cancel_booking(booking.booking_id)
    room = hotel.find_room(101)
    assert hotel.is_room_available(room, date(2030, 5, 1), date(2030, 5, 5))


# ----- Hotel --------------------------------------------------------------
def test_available_rooms_sorted_by_price():
    """Free rooms are sorted by price and filtered by type."""
    hotel = make_test_hotel()
    rooms = hotel.get_available_rooms(date(2030, 5, 1), date(2030, 5, 2))
    assert [r.number for r in rooms] == [101, 201]
    suites = hotel.get_available_rooms(date(2030, 5, 1), date(2030, 5, 2),
                                       "Suite")
    assert [r.number for r in suites] == [201]


def test_duplicate_email_returns_existing_guest():
    """Registering a known email returns the same guest."""
    hotel = make_test_hotel()
    again = hotel.register_guest("Someone Else", "TEST@example.com",
                                 "1234567")
    assert again.guest_id == "G001"
    assert len(hotel.guests) == 1


def test_report_revenue():
    """The report counts only active bookings as revenue."""
    hotel = make_test_hotel()
    hotel.make_booking("G001", 101, date(2030, 5, 1), date(2030, 5, 3))
    cancelled = hotel.make_booking("G001", 201, date(2030, 5, 1),
                                   date(2030, 5, 3))
    hotel.cancel_booking(cancelled.booking_id)
    report = hotel.generate_report()
    assert report["total_revenue"] == 160           # cancelled not counted
    assert report["cancelled_bookings"] == 1


# ----- File handling ------------------------------------------------------
def test_save_and_load_round_trip():
    """Saving then loading gives back the same data."""
    hotel = make_test_hotel()
    hotel.make_booking("G001", 201, date(2030, 5, 1), date(2030, 5, 4))
    with tempfile.TemporaryDirectory() as folder:
        assert fh.save_hotel(hotel, folder)
        loaded = Hotel("Loaded Hotel")
        skipped = fh.load_hotel(loaded, folder)
        assert skipped == 0
        assert len(loaded.rooms) == 2
        assert loaded.find_guest("G001").name == "Test Guest"
        assert loaded.bookings[0].calculate_total() == 600


def test_missing_and_broken_files():
    """Missing files and broken rows do not crash loading."""
    with tempfile.TemporaryDirectory() as folder:
        hotel = Hotel("Empty Hotel")
        assert fh.load_hotel(hotel, folder) == 0     # no files: no crash
        with open(os.path.join(folder, "rooms.csv"), "w") as file:
            file.write("room_number,room_type,price_per_night\n"
                       "101,Single,80\n"
                       "abc,Single,80\n"            # broken number
                       "102,Castle,80\n")           # unknown type
        assert fh.load_hotel(hotel, folder) == 2     # two rows skipped
        assert list(hotel.rooms) == [101]


def run_all_tests():
    """Run every function whose name starts with 'test_'."""
    tests = [(name, func) for name, func in globals().items()
             if name.startswith("test_") and callable(func)]
    passed = 0
    for name, test in tests:
        try:
            test()
            print(f"PASS  {name}")
            passed += 1
        except AssertionError as error:
            print(f"FAIL  {name}: {error}")
    print(f"\n{passed}/{len(tests)} tests passed.")


if __name__ == "__main__":
    run_all_tests()
