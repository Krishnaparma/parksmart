"""Parking browse / detail / map blueprint."""
from flask import Blueprint, render_template, request, jsonify
from data_store import DataStore

parking_bp = Blueprint("parking", __name__)


@parking_bp.route("/")
def browse():
    store = DataStore.get_instance()
    q = {
        "area": request.args.get("area", ""),
        "city": request.args.get("city", ""),
        "min_slots": request.args.get("min_slots", 0, type=int),
        "max_price": request.args.get("max_price", 0.0, type=float),
        "vehicle_type": request.args.get("vehicle_type", ""),
    }
    results = store.search_parking(q)
    suggestions = store.area_autocomplete(q["area"] or "") if q["area"] else []
    return render_template("parking/browse.html", lots=results, q=q, suggestions=suggestions)


@parking_bp.route("/<lot_id>")
def detail(lot_id):
    store = DataStore.get_instance()
    lot = store.parking_lots.get(lot_id)
    if not lot:
        return render_template("404.html"), 404
    nearest = store.nearest_parking(lot_id, k=4)
    return render_template("parking/detail.html", lot=lot, nearest=nearest)


@parking_bp.route("/nearby")
def nearby():
    store = DataStore.get_instance()
    try:
        lat = float(request.args.get("lat", 28.6139))
        lon = float(request.args.get("lon", 77.2090))
    except ValueError:
        lat, lon = 28.6139, 77.2090
    lots = store.parking_near_coords(lat, lon, k=8)
    return render_template("parking/nearby.html", lots=lots, lat=lat, lon=lon)


@parking_bp.route("/autocomplete")
def autocomplete():
    prefix = request.args.get("q", "")
    store = DataStore.get_instance()
    return jsonify(store.area_autocomplete(prefix))
