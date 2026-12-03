from flask import Blueprint, redirect, render_template, session, url_for, request
import logging
from datetime import date
from models import VALID_SEAT_IDS

from flights import (
    search_for_flight,
    calculate_seat_price
)

from seats import (
    get_available_seats
)

from bookings import (
    get_booking_flight,
    get_booking_details,
    get_all_guest_bookings
)

from users import (
    get_guest_favourite_companion,
    get_all_guest_companions,
    get_guest_details,
    get_guest_support_representative
)

LOGGER = logging.getLogger(__name__)

guest_portal = Blueprint("pages", __name__)

LOGGER.info("Website blueprint created")

# !=============== Login ===============
@guest_portal.route("/login", methods = ["GET"])
def login_page():
    return render_template(
        "login.html",
    )

@guest_portal.route("/create-new-account", methods = ["GET"])
def create_account_page():
    return render_template(
        "create-account.html",
    )

@guest_portal.route("/logout", methods = ["GET"])
def log_out():
    session.pop("user_id")
    session.pop("user_type")

    return redirect("/")

# !=============== Main Portal ===============
@guest_portal.route("/", methods = ["GET"])
def home_page():
    return render_template(
        "index.html"
    )

@guest_portal.route("/flight-search", methods=["GET"])
def flight_search_page():
    origin = request.args.get('orig')
    destination = request.args.get('dest')
    flight_date = date.strptime(request.args.get('date'), "%Y%m%d")

    return render_template("flight-search.html",
                           flights = search_for_flight(origin, destination, flight_date)
    )

@guest_portal.route("/seat-select/<booking_id>", methods=["GET"])
def seat_selection_page(booking_id: int):
    flight_id = get_booking_flight(booking_id)

    return render_template("seat-selection.html",
                           bookingID=booking_id,
                           all_seats=VALID_SEAT_IDS,
                           available_seats=get_available_seats(flight_id),
                           favourite_companion=get_guest_favourite_companion(session["user_id"]),
                           all_companions=get_all_guest_companions(session["user_id"])
    )

@guest_portal.route("/pay-booking/<booking_id>", methods=["GET"])
def pay_for_booking(booking_id: int):
    flight_id = get_booking_flight(booking_id)
    price = f"£{calculate_seat_price(flight_id, len(get_booking_details(booking_id)["companions"])):,.2f}"

    return render_template("pay-booking.html",
                            bookingID=booking_id,
                            price=price
    )

# !=============== Profile ===============
@guest_portal.route("/guest-profile", methods=["GET"])
def guest_profile_page():
    if "user_type" not in session:
        return redirect("/login")

    if session["user_type"] == "admin":
        return redirect("/employee/admin")

    if session["user_type"] == "operations":
        return redirect("/employee/operations")

    if session["user_type"] == "support":
        return redirect("/employee/support-all-guests")

    if session["user_type"] in ["check-in", "gate"]:
        return redirect("/employee/gate-check-flights")

    if session["user_type"] != "guest":
        return redirect("/login")


    return render_template("guest-profile.html",
                           guest_details=get_guest_details(session["user_id"], "guest"),
                           support_details=get_guest_support_representative(session["user_id"])
    )

@guest_portal.route("/guest-profile-bookings", methods=["GET"])
def guest_profile_bookings_page():
    if "user_type" not in session or session["user_type"] != "guest":
        return redirect("/login")

    return render_template("guest-profile-bookings.html",
                           guest_details=get_guest_details(session["user_id"], "guest"),
                           support_details=get_guest_support_representative(session["user_id"]),
                           bookings=get_all_guest_bookings(session["user_id"]) # TODO: Could be nice to have an option to reverse the order
        )

@guest_portal.route("/guest-profile-booking-details/<booking_id>", methods=["GET"])
def guest_profile_booking_details_page(booking_id: int):
    if "user_type" not in session or session["user_type"] != "guest":
        return redirect("/login")

    # TODO: Add validation for checking booking ownership

    return render_template("guest-profile-booking-details.html",
                           guest_details=get_guest_details(session["user_id"], "guest"),
                           support_details=get_guest_support_representative(session["user_id"]),
                           booking_details=get_booking_details(booking_id)
        )

@guest_portal.route("/guest-profile-companions", methods=["GET"])
def guest_profile_companions_page():
    if "user_type" not in session or session["user_type"] != "guest":
        return redirect("/login")

    return render_template("guest-profile-companions.html",
                           guest_details=get_guest_details(session["user_id"], "guest"),
                           support_details=get_guest_support_representative(session["user_id"]),
                           companions=get_all_guest_companions(session["user_id"])
        )