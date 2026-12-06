
from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
import json
import os

app = Flask(__name__)
app.secret_key = "grandstay-demo-secret"

DATA_FILE = "bookings.json"

ROOMS = {
    "Single": {"number": 2, "price": 5000},
    "Double": {"number": 2, "price": 8000},
    "Luxury": {"number": 2, "price": 12000}
}


def load_bookings():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    return []


def save_bookings(bookings):
    with open(DATA_FILE, "w") as file:
        json.dump(bookings, file, indent=4)


def available_room(room_type, checkin, checkout):
    bookings = load_bookings()

    occupied = 0
    for booking in bookings:
        if booking["room_type"] == room_type:
            if checkin < booking["checkout"] and checkout > booking["checkin"]:
                occupied += 1

    if occupied < ROOMS[room_type]["number"]:
        return True
    return False


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/booking", methods=["GET", "POST"])
def booking():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        room_type = request.form["room_type"]
        checkin = request.form["checkin"]
        checkout = request.form["checkout"]

        try:
            start = datetime.strptime(checkin, "%Y-%m-%d")
            end = datetime.strptime(checkout, "%Y-%m-%d")

            if not name or not email:
                raise ValueError

            if room_type not in ROOMS:
                raise ValueError

            if start.date() < datetime.today().date() or end <= start:
                flash("Please select valid booking dates.")
                return redirect(url_for("booking"))

        except ValueError:
            flash("Please enter valid booking information.")
            return redirect(url_for("booking"))

        if not available_room(room_type, checkin, checkout):
            flash("Sorry! No rooms available for these dates.")
            return redirect(url_for("booking"))

        nights = (end - start).days
        total = nights * ROOMS[room_type]["price"]

        bookings = load_bookings()

        new_booking = {
            "id": len(bookings) + 1,
            "name": name,
            "email": email,
            "room_type": room_type,
            "checkin": checkin,
            "checkout": checkout,
            "nights": nights,
            "total": total
        }

        bookings.append(new_booking)
        save_bookings(bookings)

        return render_template("confirmation.html", booking=new_booking)

    return render_template("booking.html", rooms=ROOMS)


@app.route("/my-bookings")
def my_bookings():
    bookings = load_bookings()
    return render_template("my_bookings.html", bookings=bookings)


@app.route("/cancel/<int:booking_id>", methods=["POST"])
def cancel_booking(booking_id):
    bookings = load_bookings()
    bookings = [b for b in bookings if b["id"] != booking_id]
    save_bookings(bookings)
    flash("Booking cancelled successfully.")
    return redirect(url_for("my_bookings"))


@app.route("/admin")
def admin():
    bookings = load_bookings()
    revenue = sum(b["total"] for b in bookings)
    return render_template(
        "admin.html",
        bookings=bookings,
        revenue=revenue,
        rooms=ROOMS
    )


if __name__ == "__main__":
    app.run(debug=True)
