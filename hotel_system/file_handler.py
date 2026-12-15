"""
File input/output for the hotel booking system.

Data is stored in three CSV files inside the data/ folder:
rooms.csv, guests.csv and bookings.csv. Each file has a header row.
Bookings refer to guests and rooms by ID, so rooms and guests must be
loaded first.
"""

import csv
import os
from datetime import datetime

from hotel_system.models import Room, Guest, Booking, parse_date
from hotel_system.exceptions import HotelError

ROOMS_FILE = "rooms.csv"
GUESTS_FILE = "guests.csv"
BOOKINGS_FILE = "bookings.csv"

ROOMS_HEADER = ["room_number", "room_type", "price_per_night"]
GUESTS_HEADER = ["guest_id", "name", "email", "phone"]
BOOKINGS_HEADER = ["booking_id", "guest_id", "room_number",
                   "check_in", "check_out", "status"]


def read_csv_rows(path):
    """Read a CSV file and return its data rows (without the header).

    If the file does not exist yet, an empty list is returned so the
    program can still start with no data.
    """
    try:
        with open(path, "r", newline="", encoding="utf-8") as file:
            reader = csv.reader(file)
            next(reader, None)                 # skip the header row
            return [row for row in reader if row]   # ignore blank lines
    except FileNotFoundError:
        print(f"Note: {path} not found - starting with no data for it.")
        return []


def write_csv_rows(path, header, rows):
    """Write a header and a list of rows to a CSV file (overwrites it)."""
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)


def load_hotel(hotel, data_dir):
    """Fill a Hotel object with the rooms, guests and bookings stored in
    data_dir. Rows that are broken are skipped with a warning instead of
    crashing the program. Returns the number of skipped rows."""
    skipped = 0

    for row in read_csv_rows(os.path.join(data_dir, ROOMS_FILE)):
        try:
            hotel.add_room(Room.from_csv_row(row))
        except (ValueError, IndexError) as error:
            print(f"Warning: skipped room row {row} ({error})")
            skipped += 1

    for row in read_csv_rows(os.path.join(data_dir, GUESTS_FILE)):
        try:
            guest = Guest.from_csv_row(row)
            hotel.guests[guest.guest_id] = guest
        except (HotelError, IndexError) as error:
            print(f"Warning: skipped guest row {row} ({error})")
            skipped += 1

    for row in read_csv_rows(os.path.join(data_dir, BOOKINGS_FILE)):
        try:
            booking = Booking(
                booking_id=row[0],
                guest=hotel.find_guest(row[1]),
                room=hotel.find_room(int(row[2])),
                check_in=parse_date(row[3]),
                check_out=parse_date(row[4]),
                status=row[5],
            )
            hotel.bookings.append(booking)
        except (HotelError, ValueError, IndexError) as error:
            print(f"Warning: skipped booking row {row} ({error})")
            skipped += 1

    return skipped


def save_hotel(hotel, data_dir):
    """Save all rooms, guests and bookings of the hotel to data_dir.

    Returns True on success, False if the files could not be written.
    """
    try:
        os.makedirs(data_dir, exist_ok=True)
        write_csv_rows(os.path.join(data_dir, ROOMS_FILE), ROOMS_HEADER,
                       [r.to_csv_row() for r in hotel.rooms.values()])
        write_csv_rows(os.path.join(data_dir, GUESTS_FILE), GUESTS_HEADER,
                       [g.to_csv_row() for g in hotel.guests.values()])
        write_csv_rows(os.path.join(data_dir, BOOKINGS_FILE),
                       BOOKINGS_HEADER,
                       [b.to_csv_row() for b in hotel.bookings])
        return True
    except OSError as error:            # e.g. no permission, disk full
        print(f"Error: could not save data ({error}).")
        return False


def export_report(report, hotel_name, path):
    """Write a hotel report dictionary to a readable text file."""
    lines = [
        f"{hotel_name} - Booking Report",
        f"Generated: {datetime.now().strftime('%d.%m.%Y %H:%M')}",
        "-" * 40,
        f"Rooms:              {report['total_rooms']}",
        f"Registered guests:  {report['total_guests']}",
        f"Active bookings:    {report['active_bookings']}",
        f"Cancelled bookings: {report['cancelled_bookings']}",
        f"Nights booked:      {report['nights_booked']}",
        "",
        "Revenue by room type:",
    ]
    for room_type, revenue in report["revenue_by_type"].items():
        lines.append(f"  {room_type:<8} EUR {revenue:>10.2f}")
    lines.append(f"  {'TOTAL':<8} EUR {report['total_revenue']:>10.2f}")

    with open(path, "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")
