"""Owner dashboard: add lot, update size, see bookings & earnings."""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from data_store import DataStore
from auth import require_login

owner_bp = Blueprint("owner", __name__)


@owner_bp.route("/dashboard")
@require_login(role="owner")
def dashboard():
    store = DataStore.get_instance()
    lots = store.get_lots_by_owner(session["uid"])
    total_slots = sum(l["total_slots"] for l in lots)
    booked_slots = sum(l["total_slots"] - l["available_slots"] for l in lots)
    return render_template("owner/dashboard.html",
                           lots=lots,
                           total_slots=total_slots,
                           booked_slots=booked_slots,
                           utilization=(booked_slots / total_slots * 100) if total_slots else 0)


@owner_bp.route("/add-lot", methods=["GET", "POST"])
@require_login(role="owner")
def add_lot():
    if request.method == "POST":
        try:
            store = DataStore.get_instance()
            lot = store.add_parking_lot(
                owner_id=session["uid"],
                name=request.form["name"].strip(),
                address=request.form["address"].strip(),
                area=request.form["area"].strip(),
                city=request.form["city"].strip(),
                lat=float(request.form["lat"]),
                lon=float(request.form["lon"]),
                total_slots=int(request.form["total_slots"]),
                available_slots=int(request.form["total_slots"]),
                price_per_hour=float(request.form["price_per_hour"]),
                vehicle_type=request.form["vehicle_type"],
                amenities=request.form.getlist("amenities"),
            )
            flash(f"Parking lot '{lot['name']}' created!", "success")
            return redirect(url_for("owner.dashboard"))
        except (KeyError, ValueError) as e:
            flash(f"Invalid input: {e}", "danger")

        # rebuild suggestions if area field exists
        prefix = request.form.get("area", "")
        suggestions = store.area_autocomplete(prefix) if prefix else []
        return render_template("owner/add_lot.html", suggestions=suggestions)

    return render_template("owner/add_lot.html", suggestions=[])


@owner_bp.route("/edit/<lot_id>", methods=["GET", "POST"])
@require_login(role="owner")
def edit_lot(lot_id):
    store = DataStore.get_instance()
    lot = store.parking_lots.get(lot_id)
    if not lot or lot["owner_id"] != session["uid"]:
        flash("Not authorized.", "danger")
        return redirect(url_for("owner.dashboard"))

    if request.method == "POST":
        try:
            new_total = int(request.form["total_slots"])
            new_price = float(request.form["price_per_hour"])
            store.update_lot_capacity(session["uid"], lot_id, new_total)
            lot["price_per_hour"] = new_price
            store.parking_lots.put(lot_id, lot)
            flash("Lot updated.", "success")
            return redirect(url_for("owner.dashboard"))
        except (KeyError, ValueError):
            flash("Invalid input.", "danger")

    return render_template("owner/edit_lot.html", lot=lot)
