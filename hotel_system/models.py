"""
Core classes of the hotel booking system.

* Room    - a single hotel room with a type and a nightly price
* Guest   - a registered guest with validated contact details
* Booking - links one Guest to one Room for a date range
* Hotel   - manages all rooms, guests and bookings (composition)
"""

from datetime import datetime, date

from hotel_system.exceptions import (
    InvalidGuestDataException,
    InvalidDateException,
    RoomUnavailableException,
    NotFoundException,
)

DATE_FORMAT = "%d.%m.%Y"     # dd.mm.yyyy, the format used across the app
ROOM_TYPES = ("Single", "Double", "Suite")
MAX_NIGHTS = 30              # longest stay the hotel accepts


def parse_date(text):
    """Convert a 'dd.mm.yyyy' string into a date object.

    Uses datetime.strptime, which also rejects impossible dates such
    as 31.02.2027. Raises InvalidDateException if the text is invalid.
    """
    try:
        return datetime.strptime(text.strip(), DATE_FORMAT).date()
    except ValueError:
        raise InvalidDateException(
            f"'{text}' is not a valid date in dd.mm.yyyy format.")


def format_date(day):
    """Convert a date object back into a 'dd.mm.yyyy' string."""
    return day.strftime(DATE_FORMAT)


##########################################################################
class Room:
    """A hotel room.

    Attributes: number (int), room_type (str), price_per_night (float)
    Methods: set_price(), calculate_cost(), to_csv_row(), from_csv_row()
    """

    def __init__(self, number, room_type, price_per_night):
        """Create a room; the type and price are validated."""
        if room_type not in ROOM_TYPES:
            raise ValueError(f"Room type must be one of {ROOM_TYPES}.")
        self.number = int(number)
        self.room_type = room_type
        self.set_price(price_per_night)

    def __str__(self):
        """Return a one-line description of the room."""
        return (f"Room {self.number} | {self.room_type:<6} | "
                f"EUR {self.price_per_night:.2f}/night")

    def set_price(self, price):
        """Set the nightly price; it must be a positive number."""
        price = float(price)
        if price <= 0:
            raise ValueError("Price per night must be greater than 0.")
        self.price_per_night = price

    def calculate_cost(self, nights):
        """Return the cost of staying in this room for a number of nights."""
        return self.price_per_night * nights

    def to_csv_row(self):
        """Return the room as a list of values for writing to a CSV file."""
        return [self.number, self.room_type, f"{self.price_per_night:.2f}"]

    @classmethod
    def from_csv_row(cls, row):
        """Create a Room object from a CSV row (a list of strings)."""
        return cls(int(row[0]), row[1], float(row[2]))


##########################################################################
class Guest:
    """A registered hotel guest.

    Attributes: guest_id (str), name (str), email (str), phone (str)
    Methods: set_name(), set_email(), set_phone(), to_csv_row(),
             from_csv_row()
    """

    def __init__(self, guest_id, name, email, phone):
        """Create a guest; name, email and phone are validated."""
        self.guest_id = guest_id
        self.set_name(name)
        self.set_email(email)
        self.set_phone(phone)

    def __str__(self):
        """Return a one-line description of the guest."""
        return f"{self.guest_id} | {self.name} | {self.email} | {self.phone}"

    def set_name(self, name):
        """Set the name if it has 2-50 characters made of letters,
        spaces, hyphens or apostrophes."""
        name = name.strip()
        allowed = name.replace(" ", "").replace("-", "").replace("'", "")
        if 2 <= len(name) <= 50 and allowed.isalpha():
            self.name = name
        else:
            raise InvalidGuestDataException("name", name)

    def set_email(self, email):
        """Set the email if it has exactly one '@' and a '.' after it."""
        email = email.strip().lower()
        if email.count("@") == 1:
            local_part, domain = email.split("@")
            if local_part and "." in domain and not domain.startswith("."):
                self.email = email
                return
        raise InvalidGuestDataException("email", email)

    def set_phone(self, phone):
        """Set the phone number if it has 7-15 digits (an optional
        leading '+' and spaces are allowed)."""
        phone = phone.strip()
        digits = phone.replace(" ", "")
        if digits.startswith("+"):
            digits = digits[1:]
        if digits.isdigit() and 7 <= len(digits) <= 15:
            self.phone = phone
        else:
            raise InvalidGuestDataException("phone number", phone)

    def to_csv_row(self):
        """Return the guest as a list of values for writing to a CSV file."""
        return [self.guest_id, self.name, self.email, self.phone]

    @classmethod
    def from_csv_row(cls, row):
        """Create a Guest object from a CSV row (a list of strings)."""
        return cls(row[0], row[1], row[2], row[3])


##########################################################################
class Booking:
    """A reservation of one room by one guest for a range of dates.

    Attributes: booking_id (str), guest (Guest), room (Room),
                check_in (date), check_out (date), status (str)
    Methods: get_nights(), calculate_total(), overlaps(), cancel(),
             is_active(), to_csv_row()
    """

    def __init__(self, booking_id, guest, room, check_in, check_out,
                 status="active"):
        """Create a booking; check-out must be after check-in."""
        if check_out <= check_in:
            raise InvalidDateException(
                "Check-out date must be after the check-in date.")
        self.booking_id = booking_id
        self.guest = guest          # a Guest object, not just an ID
        self.room = room            # a Room object, not just a number
        self.check_in = check_in
        self.check_out = check_out
        self.status = status

    def __str__(self):
        """Return a one-line summary of the booking and its price."""
        return (f"{self.booking_id} | {self.guest.name:<18} | "
                f"Room {self.room.number} | "
                f"{format_date(self.check_in)} - "
                f"{format_date(self.check_out)} | "
                f"{self.get_nights()} night(s) | "
                f"EUR {self.calculate_total():.2f} | {self.status}")

    def get_nights(self):
        """Return the number of nights between check-in and check-out."""
        return (self.check_out - self.check_in).days

    def calculate_total(self):
        """Return the total price of the stay."""
        return self.room.calculate_cost(self.get_nights())

    def overlaps(self, check_in, check_out):
        """Return True if this active booking clashes with the given dates.

        Two stays overlap when each one starts before the other ends.
        Check-out day is free again, so a new guest may check in on it.
        """
        if not self.is_active():
            return False
        return check_in < self.check_out and self.check_in < check_out

    def cancel(self):
        """Mark the booking as cancelled (it stays in the history)."""
        self.status = "cancelled"

    def is_active(self):
        """Return True if the booking has not been cancelled."""
        return self.status == "active"

    def to_csv_row(self):
        """Return the booking as a list of values for writing to a CSV
        file. Guest and room are stored by ID and number."""
        return [self.booking_id, self.guest.guest_id, self.room.number,
                format_date(self.check_in), format_date(self.check_out),
                self.status]


##########################################################################
class Hotel:
    """The hotel, which owns and manages rooms, guests and bookings.

    Attributes: name (str), rooms (dict), guests (dict), bookings (list)
    Methods: add_room(), register_guest(), find_room(), find_guest(),
             is_room_available(), get_available_rooms(), make_booking(),
             cancel_booking(), get_guest_bookings(), generate_report()
    """

    def __init__(self, name):
        """Create an empty hotel with the given name."""
        self.name = name
        self.rooms = {}       # room number -> Room
        self.guests = {}      # guest ID    -> Guest
        self.bookings = []    # list of Booking objects

    def __str__(self):
        """Return a short summary of rooms, guests and bookings."""
        active = len([b for b in self.bookings if b.is_active()])
        return (f"{self.name}: {len(self.rooms)} rooms, "
                f"{len(self.guests)} guests, {active} active bookings")

    # ----- rooms and guests ---------------------------------------------
    def add_room(self, room):
        """Add a Room to the hotel. Room numbers must be unique."""
        if room.number in self.rooms:
            raise ValueError(f"Room {room.number} already exists.")
        self.rooms[room.number] = room

    def register_guest(self, name, email, phone):
        """Create a new Guest with the next free ID and return it.

        If the email is already registered, the existing guest is
        returned instead of creating a duplicate.
        """
        for guest in self.guests.values():
            if guest.email == email.strip().lower():
                return guest
        guest_id = self._next_id("G", self.guests.keys())
        guest = Guest(guest_id, name, email, phone)   # validates the input
        self.guests[guest_id] = guest
        return guest

    def find_room(self, number):
        """Return the Room with this number or raise NotFoundException."""
        if number not in self.rooms:
            raise NotFoundException("room", number)
        return self.rooms[number]

    def find_guest(self, guest_id):
        """Return the Guest with this ID or raise NotFoundException."""
        guest_id = guest_id.strip().upper()
        if guest_id not in self.guests:
            raise NotFoundException("guest", guest_id)
        return self.guests[guest_id]

    # ----- availability and bookings ------------------------------------
    def is_room_available(self, room, check_in, check_out):
        """Return True if no active booking of this room overlaps the dates."""
        for booking in self.bookings:
            if booking.room is room and booking.overlaps(check_in, check_out):
                return False
        return True

    def get_available_rooms(self, check_in, check_out, room_type=None):
        """Return a list of rooms free for the dates, optionally of one type,
        sorted from cheapest to most expensive."""
        available = []
        for room in self.rooms.values():
            if room_type and room.room_type != room_type:
                continue
            if self.is_room_available(room, check_in, check_out):
                available.append(room)
        return sorted(available, key=lambda r: r.price_per_night)

    def make_booking(self, guest_id, room_number, check_in, check_out):
        """Book a room for a guest after checking all business rules.

        Raises InvalidDateException, NotFoundException or
        RoomUnavailableException if the booking is not allowed.
        """
        if check_in < date.today():
            raise InvalidDateException("Check-in date cannot be in the past.")
        if (check_out - check_in).days > MAX_NIGHTS:
            raise InvalidDateException(
                f"Stays are limited to {MAX_NIGHTS} nights.")
        guest = self.find_guest(guest_id)
        room = self.find_room(room_number)
        if not self.is_room_available(room, check_in, check_out):
            raise RoomUnavailableException(room.number,
                                           format_date(check_in),
                                           format_date(check_out))
        booking_ids = [b.booking_id for b in self.bookings]
        booking = Booking(self._next_id("B", booking_ids), guest, room,
                          check_in, check_out)
        self.bookings.append(booking)
        return booking

    def cancel_booking(self, booking_id):
        """Cancel an active booking by its ID and return it."""
        booking_id = booking_id.strip().upper()
        for booking in self.bookings:
            if booking.booking_id == booking_id:
                if not booking.is_active():
                    raise ValueError(f"{booking_id} is already cancelled.")
                booking.cancel()
                return booking
        raise NotFoundException("booking", booking_id)

    def get_guest_bookings(self, guest_id):
        """Return all bookings (active and cancelled) of one guest."""
        guest = self.find_guest(guest_id)
        return [b for b in self.bookings if b.guest is guest]

    # ----- reporting ----------------------------------------------------
    def generate_report(self):
        """Return a dictionary summarising bookings and revenue."""
        active = [b for b in self.bookings if b.is_active()]
        revenue_by_type = {room_type: 0.0 for room_type in ROOM_TYPES}
        for booking in active:
            revenue_by_type[booking.room.room_type] += \
                booking.calculate_total()
        return {
            "total_rooms": len(self.rooms),
            "total_guests": len(self.guests),
            "active_bookings": len(active),
            "cancelled_bookings": len(self.bookings) - len(active),
            "nights_booked": sum(b.get_nights() for b in active),
            "revenue_by_type": revenue_by_type,
            "total_revenue": sum(revenue_by_type.values()),
        }

    # ----- helper -------------------------------------------------------
    @staticmethod
    def _next_id(prefix, existing_ids):
        """Return the next ID such as 'G004' after the highest existing one."""
        numbers = [int(i[1:]) for i in existing_ids if i[1:].isdigit()]
        next_number = max(numbers, default=0) + 1
        return f"{prefix}{next_number:03d}"
