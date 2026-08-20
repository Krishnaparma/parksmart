"""Booking + payment + receipt blueprint."""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from data_store import DataStore
from auth import require_login
from utils.payment import process_payment
from utils.receipt import render_receipt

booking_bp = Blueprint("booking", __name__)


@booking_bp.route("/<lot_id>", methods=["GET", "POST"])
@require_login(role="customer")
def book(lot_id):
    store = DataStore.get_instance()
    lot = store.parking_lots.get(lot_id)
    if not lot:
        flash("Parking lot not found.", "danger")
        return redirect(url_for("parking.browse"))

    if request.method == "POST":
        try:
            hours = int(request.form["hours"])
            vehicle_no = request.form["vehicle_no"].strip().upper()
            method = request.form["payment_method"]
        except (KeyError, ValueError):
            flash("Please fill all fields correctly.", "danger")
            return render_template("booking/book.html", lot=lot)

        try:
            booking = store.create_booking(
                user_id=session["uid"],
                lot_id=lot_id,
                hours=hours,
                vehicle_no=vehicle_no,
                payment_method=method,
            )
        except ValueError as e:
            if str(e) == "FULL_WAITLIST":
                flash("Sorry, this lot is full. You've been added to the waitlist.", "warning")
                return redirect(url_for("parking.detail", lot_id=lot_id))
            flash(str(e), "danger")
            return render_template("booking/book.html", lot=lot)

        # Process payment
        ok, txn_id = process_payment(method, booking["amount"], booking["booking_id"])
        if not ok:
            store.cancel_booking(session["uid"], booking["booking_id"])
            flash("Payment failed. Please try a different method.", "danger")
            return render_template("booking/book.html", lot=lot)

        booking["transaction_id"] = txn_id
        booking["status"] = "PAID"
        store.bookings.put(booking["booking_id"], booking)
        flash("Payment successful! Receipt below.", "success")
        return redirect(url_for("booking.receipt", booking_id=booking["booking_id"]))

    return render_template("booking/book.html", lot=lot)


@booking_bp.route("/receipt/<booking_id>")
@require_login(role="customer")
def receipt(booking_id):
    store = DataStore.get_instance()
    booking = store.get_booking(booking_id)
    if not booking or booking["user_id"] != session["uid"]:
        flash("Receipt not available.", "danger")
        return redirect(url_for("parking.browse"))
    return render_template("booking/receipt.html", booking=booking)


@booking_bp.route("/my")
@require_login(role="customer")
def my_bookings():
    store = DataStore.get_instance()
    bookings = store.bookings_for_user(session["uid"])
    return render_template("booking/my_bookings.html", bookings=bookings)


@booking_bp.route("/cancel/<booking_id>", methods=["POST"])
@require_login(role="customer")
def cancel(booking_id):
    store = DataStore.get_instance()
    try:
        store.cancel_booking(session["uid"], booking_id)
        flash("Booking cancelled. Refund will be processed in 3–5 business days.", "info")
    except PermissionError:
        flash("Not authorized.", "danger")
    return redirect(url_for("booking.my_bookings"))


@booking_bp.route("/receipt/<booking_id>.pdf")
@require_login(role="customer")
def receipt_pdf(booking_id):
    """Generate a printable HTML 'PDF-like' receipt."""
    store = DataStore.get_instance()
    booking = store.get_booking(booking_id)
    if not booking or booking["user_id"] != session["uid"]:
        return ("", 404)
    html = render_receipt(booking)
    return html, 200, {"Content-Type": "text/html"}
