
import json
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "bookings.json"

AVAILABLE_FLIGHTS = {
    "5J-560": {"route": "MNL -> CEB", "time": "08:00 AM", "price": 2450.00},
    "PR-1845": {"route": "MNL -> DVO", "time": "10:30 AM", "price": 3200.00},
    "5J-647": {"route": "MNL -> ILO", "time": "01:15 PM", "price": 2100.00},
    "PR-2967": {"route": "MNL -> PPS", "time": "03:45 PM", "price": 2850.00},
}


# LOAD AND SAVE BOOKINGS

def load_bookings():
    if not DATA_FILE.exists():
        return []

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_bookings(bookings):
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(bookings, file, indent=2)


# BOOKING ID

def generate_booking_id(bookings):
    existing_ids = {b.get("id", "") for b in bookings}
    counter = len(bookings) + 1

    while True:
        candidate = f"BK-{counter:04d}"

        if candidate not in existing_ids:
            return candidate

        counter += 1


# FLIGHT INFORMATION

def show_flights():
    print("\n--- AVAILABLE FLIGHTS ---")

    for code, info in AVAILABLE_FLIGHTS.items():
        print(
            f"{code:<8} | {info['route']:<10} | "
            f"{info['time']:<9} | PHP {info['price']:,.2f}"
        )


# VALIDATION

def is_valid_name(name):
    return (
        any(char.isalpha() for char in name)
        and all(
            char.isalpha() or char.isspace() or char in "-'."
            for char in name
        )
    )


def is_seat_taken(bookings, flight, date, seat, ignore_id=None):
    for booking in bookings:
        if (
            booking["flight_code"] == flight
            and booking["flight_date"] == date
            and booking["seat_number"] == seat
            and booking["id"] != ignore_id
        ):
            return True

    return False


# DISPLAY BOOKING

def print_booking(b):
    print(f"\nBooking ID : {b['id']}")
    print(f"Passenger  : {b['passenger_name']}")
    print(f"Flight     : {b['flight_code']} ({b['route']})")
    print(f"Departure  : {b['flight_date']} at {b['departure_time']}")
    print(f"Seat       : {b['seat_number']}")
    print(f"Fare Total : PHP {b['total_price']:,.2f}")
    print(f"Booked At  : {b['created_at']}")


def show_one_booking(booking):
    print_booking(booking)


# FIND BOOKING

def find_booking(bookings, booking_id):
    for booking in bookings:
        if booking["id"] == booking_id:
            return booking

    return None


# CREATE BOOKING

def create_booking(bookings):
    print("\n=== CREATE BOOKING ===")
    show_flights()

    passenger_name = input("\nPassenger full name: ").strip()

    if not is_valid_name(passenger_name):
        print("Error: Please enter a valid passenger name.")
        return

    flight_code = input("Flight code: ").strip().upper()

    if flight_code not in AVAILABLE_FLIGHTS:
        print("Error: Invalid flight code.")
        return

    flight_date = input("Flight date (YYYY-MM-DD): ").strip()

    try:
        parsed_date = datetime.strptime(
            flight_date, "%Y-%m-%d"
        ).date()

        if parsed_date < datetime.now().date():
            print("Error: Flight date cannot be in the past.")
            return

    except ValueError:
        print("Error: Use YYYY-MM-DD format.")
        return

    seat_number = input("Seat number (e.g., 12A): ").strip().upper()

    if not seat_number:
        print("Error: Seat number cannot be empty.")
        return

    if is_seat_taken(bookings, flight_code, flight_date, seat_number):
        print("Error: This seat is already taken.")
        return

    flight_info = AVAILABLE_FLIGHTS[flight_code]

    new_booking = {
        "id": generate_booking_id(bookings),
        "passenger_name": passenger_name,
        "flight_code": flight_code,
        "route": flight_info["route"],
        "departure_time": flight_info["time"],
        "flight_date": flight_date,
        "seat_number": seat_number,
        "total_price": flight_info["price"],
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    bookings.append(new_booking)
    save_bookings(bookings)

    print("\nBooking created successfully!")
    print_booking(new_booking)


# READ BOOKINGS

def read_bookings(bookings):
    print("\n=== VIEW BOOKINGS ===")

    if not bookings:
        print("No bookings found.")
        return

    print("1. View all bookings")
    print("2. Search by Booking ID or Passenger Name")

    choice = input("Choose option (1/2): ").strip()

    if choice == "1":
        for booking in bookings:
            print_booking(booking)

    elif choice == "2":
        query = input("Enter Booking ID or Passenger Name: ").strip().lower()

        if not query:
            print("Please enter a search term.")
            return

        matches = [
            b for b in bookings
            if query in b["id"].lower()
            or query in b["passenger_name"].lower()
        ]

        if not matches:
            print("No matching bookings found.")
            return

        for booking in matches:
            print_booking(booking)

    else:
        print("Invalid option.")


# UPDATE BOOKING

def update_booking(bookings):
    print("\n=== UPDATE BOOKING ===")

    if not bookings:
        print("No bookings to update.")
        return

    booking_id = input("Enter Booking ID to update: ").strip()
    booking = find_booking(bookings, booking_id)

    if booking is None:
        print("Booking not found.")
        return

    show_one_booking(booking)
    print("\nPress Enter to keep the current value.")

    new_passenger = input(
        f"New passenger name ({booking['passenger_name']}): "
    ).strip()

    if new_passenger:
        if not is_valid_name(new_passenger):
            print("Invalid passenger name.")
            return

    new_flight = input(
        f"New flight code ({booking['flight_code']}): "
    ).strip().upper()

    target_flight = new_flight if new_flight else booking["flight_code"]

    if target_flight not in AVAILABLE_FLIGHTS:
        print("Invalid flight code.")
        return

    new_date = input(
        f"New date ({booking['flight_date']}): "
    ).strip()

    target_date = new_date if new_date else booking["flight_date"]

    try:
        parsed_date = datetime.strptime(
            target_date, "%Y-%m-%d"
        ).date()

        if parsed_date < datetime.now().date():
            print("Flight date cannot be in the past.")
            return

    except ValueError:
        print("Invalid date format.")
        return

    new_seat = input(
        f"New seat ({booking['seat_number']}): "
    ).strip().upper()

    target_seat = new_seat if new_seat else booking["seat_number"]

    if not target_seat:
        print("Seat number cannot be empty.")
        return

    if is_seat_taken(
        bookings,
        target_flight,
        target_date,
        target_seat,
        ignore_id=booking["id"]
    ):
        print("That seat is already taken. Update stopped.")
        return

    flight_info = AVAILABLE_FLIGHTS[target_flight]

    booking["passenger_name"] = new_passenger if new_passenger else booking["passenger_name"]
    booking["flight_code"] = target_flight
    booking["route"] = flight_info["route"]
    booking["departure_time"] = flight_info["time"]
    booking["flight_date"] = target_date
    booking["seat_number"] = target_seat
    booking["total_price"] = flight_info["price"]

    save_bookings(bookings)

    print("\nBooking updated successfully!")
    show_one_booking(booking)


# DELETE BOOKING

def delete_booking(bookings):
    print("\n=== DELETE BOOKING ===")

    if not bookings:
        print("No bookings to delete.")
        return

    booking_id = input("Enter Booking ID to delete: ").strip()
    booking = find_booking(bookings, booking_id)

    if booking is None:
        print("Booking not found.")
        return

    show_one_booking(booking)

    confirm = input(
        "\nType YES to delete this booking: "
    ).strip().upper()

    if confirm == "YES":
        bookings.remove(booking)
        save_bookings(bookings)
        print("Booking deleted successfully!")

    else:
        print("Delete cancelled.")


# MAIN MENU

def main():
    bookings = load_bookings()

    while True:
        print("\n================================")
        print("   FLIGHT BOOKING MANAGEMENT")
        print("================================")
        print("1. Create Booking")
        print("2. View Bookings")
        print("3. Update Booking")
        print("4. Delete Booking")
        print("5. Exit")

        choice = input("\nEnter your choice (1-5): ").strip()

        if choice == "1":
            create_booking(bookings)

        elif choice == "2":
            read_bookings(bookings)

        elif choice == "3":
            update_booking(bookings)

        elif choice == "4":
            delete_booking(bookings)

        elif choice == "5":
            print("Thank you for using the system!")
            break

        else:
            print("Invalid choice. Please select 1-5.")


if __name__ == "__main__":
    main()
