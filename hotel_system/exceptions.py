"""
Custom exceptions for the hotel booking system.

Every exception inherits from HotelError, so the menu in main.py can
catch any hotel-related problem with a single ``except HotelError``,
while still giving the user a specific, helpful message.
"""


class HotelError(Exception):
    """Base class for all errors raised by the hotel system."""


class InvalidGuestDataException(HotelError):
    """Raised when a guest's name, email or phone number is invalid."""

    def __init__(self, field, value):
        """Store the details needed for the error message."""
        super().__init__()
        self.field = field
        self.value = value

    def __str__(self):
        """Return the error message shown to the user."""
        return f"Invalid {self.field}: '{self.value}'."


class InvalidDateException(HotelError):
    """Raised when a date is not dd.mm.yyyy or the stay is impossible."""

    def __init__(self, message):
        """Store the details needed for the error message."""
        super().__init__()
        self.message = message

    def __str__(self):
        """Return the error message shown to the user."""
        return self.message


class RoomUnavailableException(HotelError):
    """Raised when a room is already booked for the requested dates."""

    def __init__(self, room_number, check_in, check_out):
        """Store the details needed for the error message."""
        super().__init__()
        self.room_number = room_number
        self.check_in = check_in
        self.check_out = check_out

    def __str__(self):
        """Return the error message shown to the user."""
        return (f"Room {self.room_number} is not available from "
                f"{self.check_in} to {self.check_out}.")


class NotFoundException(HotelError):
    """Raised when a room, guest or booking ID does not exist."""

    def __init__(self, item_type, item_id):
        """Store the details needed for the error message."""
        super().__init__()
        self.item_type = item_type
        self.item_id = item_id

    def __str__(self):
        """Return the error message shown to the user."""
        return f"No {self.item_type} found with ID '{self.item_id}'."
