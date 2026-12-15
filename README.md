# Spree Lodge Hotel Booking System

A menu-driven Python program for the front desk of a small (fictional) Berlin hotel, **Spree Lodge Berlin**.
Staff can check which rooms are free, register guests, make and cancel bookings, and produce a revenue report.
All data is stored in CSV files, so nothing is lost when the program closes.

Built for the Python Programming module at Gisma University of Applied Sciences.
Author: Nitin Bhagat, Student ID GH1057612

## Purpose

Small independent hotels often track reservations in spreadsheets or on paper, which leads to double bookings and slow price calculations.
This program covers the core front-desk workflow:

- searching availability for specific dates
- stopping double bookings automatically
- calculating the price of a stay
- keeping a permanent record of guests and bookings

## Installation

1. Install **Python 3.10 or newer** (the menu uses `match`/`case`). Check your version with `python --version`.
2. Download the project: on this repository page, click the green **Code** button, then either copy the link and run `git clone <link>`, or choose **Download ZIP** and unzip it into one folder.
3. Open a terminal in the project folder (the one containing `main.py`).
4. No extra packages are needed. The program only uses the Python standard library (`csv`, `datetime`, `os`).

## How to run

```
python main.py
```
(On macOS/Linux you may need `python3 main.py`.)

To run the tests:
```
python test_hotel.py
```

## Example usage

```
Welcome to the Spree Lodge Berlin booking system!
Spree Lodge Berlin: 8 rooms, 4 guests, 4 active bookings

===== SPREE LODGE BERLIN - MAIN MENU =====
1. View all rooms
2. Search available rooms
...
Choose an option (1-9): 2

Search available rooms
----------------------
Check-in date (dd.mm.yyyy): 20.12.2026
Check-out date (dd.mm.yyyy): 23.12.2026
Room type (Single, Double, Suite) or Enter for any: double

3 room(s) free for 3 night(s):
Room 104 | Double | EUR 119.00/night | total EUR 357.00
Room 201 | Double | EUR 129.00/night | total EUR 387.00
Room 202 | Double | EUR 129.00/night | total EUR 387.00
```

Errors are caught and explained, and the program keeps running:
```
Check-in date (dd.mm.yyyy): 31.02.2027
'31.02.2027' is not a valid date in dd.mm.yyyy format.

Guest ID (e.g. G001): G999
Error: No guest found with ID 'G999'.
```

> New bookings cannot start in the past. When you try the program, use check-in dates after today.

## Key features

- View all rooms and search free rooms by date and room type, sorted by price
- Register guests, with validation of name, email and phone (no duplicate emails)
- Make bookings with automatic overlap checks (the check-out day can be rebooked the same day)
- Cancel bookings: they are kept in the history but no longer block the room
- Hotel report with nights booked and revenue per room type, exportable to a text file
- Auto-save to CSV after every change. Broken rows in data files are skipped with a warning instead of crashing the program
- Custom exceptions for clear error messages

## Files

| File | Purpose |
|------|---------|
| `main.py` | Entry point. Loads the data and runs the menu loop |
| `hotel_system/__init__.py` | Marks `hotel_system` as a package |
| `hotel_system/models.py` | The four core classes: `Room`, `Guest`, `Booking`, `Hotel` |
| `hotel_system/exceptions.py` | Custom exceptions (`HotelError` and its subclasses) |
| `hotel_system/file_handler.py` | Reading and writing the CSV files; report export |
| `hotel_system/utils.py` | Menu display and input helpers that re-ask until the input is valid |
| `test_hotel.py` | 17 tests covering normal use and error cases |
| `data/rooms.csv`, `data/guests.csv`, `data/bookings.csv` | Sample data |
| `reports/` | Created when a report is exported |

## Class diagram

```mermaid
classDiagram
    class Hotel {
        name
        rooms : dict
        guests : dict
        bookings : list
        add_room()
        register_guest()
        find_room()
        find_guest()
        is_room_available()
        get_available_rooms()
        make_booking()
        cancel_booking()
        get_guest_bookings()
        generate_report()
    }
    class Room {
        number
        room_type
        price_per_night
        set_price()
        calculate_cost()
        to_csv_row()
        from_csv_row()
    }
    class Guest {
        guest_id
        name
        email
        phone
        set_name()
        set_email()
        set_phone()
        to_csv_row()
        from_csv_row()
    }
    class Booking {
        booking_id
        guest : Guest
        room : Room
        check_in : date
        check_out : date
        status
        get_nights()
        calculate_total()
        overlaps()
        cancel()
        is_active()
        to_csv_row()
    }
    Hotel "1" *-- "many" Room
    Hotel "1" *-- "many" Guest
    Hotel "1" *-- "many" Booking
    Booking "many" --> "1" Guest
    Booking "many" --> "1" Room
```

## Possible future improvements

- Check-in/check-out status and invoices
- Seasonal pricing (e.g. higher prices during trade fairs)
- A graphical or web interface
- An SQLite database instead of CSV files, for multiple users at once
