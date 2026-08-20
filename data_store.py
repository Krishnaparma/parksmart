"""
In-memory data store backed by the DSA structures.

Singleton pattern so every route module sees the same state.
In production this would be replaced by SQL/NoSQL — but the
algorithms above would still drive search and ranking.
"""
from __future__ import annotations
import math
import threading
from datetime import datetime
from typing import Optional
import uuid

from dsa_structures import (
    HashMap, BST, Trie, Graph, MinHeap, WaitlistQueue, UndoStack,
)


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (math.sin(d_lat / 2) ** 2
         + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2))
         * math.sin(d_lon / 2) ** 2)
    return 2 * R * math.asin(math.sqrt(a))


class DataStore:
    _instance: Optional["DataStore"] = None
    _lock = threading.Lock()

    def __init__(self):
        # Users (customers + owners)
        self.users: HashMap = HashMap(capacity=128)        # email -> user dict
        self.users_by_id: HashMap = HashMap(capacity=128)  # uid -> user dict

        # Parking lots
        self.parking_lots: HashMap = HashMap(capacity=128)  # lot_id -> lot dict
        self.price_bst: BST = BST()                          # price -> lot dict
        self.size_bst: BST = BST()                           # total_slots -> lot dict
        self.area_trie: Trie = Trie()                        # area name autocomplete
        self.cheapest_heap: MinHeap = MinHeap()              # cheapest first

        # Geo graph (built lazily in seed)
        self.geo: Graph = Graph()

        # Bookings / receipts
        self.bookings: HashMap = HashMap(capacity=256)  # booking_id -> booking dict
        self.user_bookings: HashMap = HashMap(capacity=128)  # user_id -> list[booking_id]

        # Waitlists per lot
        self.waitlists: HashMap = HashMap(capacity=128)  # lot_id -> WaitlistQueue

        # Undo stack (last 20 actions)
        self.undo_stack: UndoStack = UndoStack()

        self._seeded = False

    @classmethod
    def get_instance(cls) -> "DataStore":
        with cls._lock:
            if cls._instance is None:
                cls._instance = cls()
            return cls._instance

    # -------------------- USERS -------------------- #
    def add_user(self, name: str, email: str, phone: str, password: str, role: str) -> dict:
        if self.users.get(email):
            raise ValueError("Email already registered")
        user = {
            "uid": "u_" + uuid.uuid4().hex[:8],
            "name": name,
            "email": email,
            "phone": phone,
            "password": password,          # demo only — plaintext
            "role": role,                  # "customer" or "owner"
            "created_at": datetime.utcnow().isoformat(),
        }
        self.users.put(email, user)
        self.users_by_id.put(user["uid"], user)
        return user

    def authenticate(self, email: str, password: str) -> Optional[dict]:
        u = self.users.get(email)
        if u and u["password"] == password:
            return u
        return None

    # -------------------- PARKING -------------------- #
    def add_parking_lot(self, owner_id: str, name: str, address: str, area: str,
                        city: str, lat: float, lon: float,
                        total_slots: int, available_slots: int,
                        price_per_hour: float, vehicle_type: str,
                        amenities: list[str]) -> dict:
        lot = {
            "lot_id": "p_" + uuid.uuid4().hex[:8],
            "owner_id": owner_id,
            "name": name,
            "address": address,
            "area": area,
            "city": city,
            "lat": lat,
            "lon": lon,
            "total_slots": total_slots,
            "available_slots": available_slots,
            "price_per_hour": price_per_hour,
            "vehicle_type": vehicle_type,
            "amenities": amenities,
            "rating": 4.5,
            "created_at": datetime.utcnow().isoformat(),
        }
        self.parking_lots.put(lot["lot_id"], lot)
        self.price_bst.insert(price_per_hour, lot)
        self.size_bst.insert(total_slots, lot)
        self.area_trie.insert(area)
        self.area_trie.insert(city)
        self.cheapest_heap.push(price_per_hour, lot)
        self.waitlists.put(lot["lot_id"], WaitlistQueue())
        return lot

    def update_lot_capacity(self, owner_id: str, lot_id: str, total_slots: int) -> dict:
        lot = self.parking_lots.get(lot_id)
        if not lot or lot["owner_id"] != owner_id:
            raise PermissionError("Not authorized")
        lot["total_slots"] = total_slots
        lot["available_slots"] = min(lot["available_slots"], total_slots)
        self.parking_lots.put(lot_id, lot)
        return lot

    def get_lots_by_owner(self, owner_id: str) -> list[dict]:
        return [l for l in self.parking_lots.values() if l["owner_id"] == owner_id]

    # -------------------- SEARCH -------------------- #
    def search_parking(self, q: dict) -> list[dict]:
        """Combine filters: area / city / min_slots / max_price / vehicle_type."""
        candidates = self.parking_lots.values()
        out = []
        for lot in candidates:
            if q.get("area") and q["area"].lower() not in lot["area"].lower() \
               and q["area"].lower() not in lot["city"].lower():
                continue
            if q.get("city") and q["city"].lower() not in lot["city"].lower():
                continue
            if q.get("min_slots") and lot["available_slots"] < q["min_slots"]:
                continue
            if q.get("max_price") and lot["price_per_hour"] > q["max_price"]:
                continue
            if q.get("vehicle_type") and lot["vehicle_type"] != q["vehicle_type"]:
                continue
            out.append(lot)
        out.sort(key=lambda x: (x["price_per_hour"], -x["available_slots"]))
        return out

    def search_by_price_range(self, lo: float, hi: float) -> list[dict]:
        return self.price_bst.range_query(lo, hi)

    def search_by_min_slots(self, min_slots: int) -> list[dict]:
        return self.size_bst.range_query(min_slots, float("inf"))

    def area_autocomplete(self, prefix: str) -> list[str]:
        return self.area_trie.autocomplete(prefix)

    def get_featured_parking(self, limit: int = 6) -> list[dict]:
        lots = self.parking_lots.values()
        lots.sort(key=lambda l: (-l["rating"], l["price_per_hour"]))
        return lots[:limit]

    def nearest_parking(self, lot_id: str, k: int = 5) -> list[tuple[dict, float]]:
        ids = self.geo.dijkstra(lot_id, k=k)
        out = []
        for nid, dist in ids:
            lot = self.parking_lots.get(nid)
            if lot:
                out.append((lot, dist))
        return out

    def parking_near_coords(self, lat: float, lon: float, k: int = 5) -> list[tuple[dict, float]]:
        lots = self.parking_lots.values()
        out = []
        for lot in lots:
            d = _haversine_km(lat, lon, lot["lat"], lot["lon"])
            out.append((lot, d))
        out.sort(key=lambda x: x[1])
        return out[:k]

    # -------------------- BOOKING & PAYMENT -------------------- #
    def create_booking(self, user_id: str, lot_id: str, hours: int,
                       vehicle_no: str, payment_method: str) -> dict:
        lot = self.parking_lots.get(lot_id)
        if not lot:
            raise ValueError("Parking lot not found")
        if lot["available_slots"] <= 0:
            # Put customer on waitlist
            q: WaitlistQueue = self.waitlists.get(lot_id)
            q.enqueue(user_id, lot_id)
            raise ValueError("FULL_WAITLIST")
        amount = round(lot["price_per_hour"] * hours, 2)
        booking = {
            "booking_id": "b_" + uuid.uuid4().hex[:10],
            "user_id": user_id,
            "lot_id": lot_id,
            "lot_name": lot["name"],
            "lot_address": lot["address"],
            "hours": hours,
            "vehicle_no": vehicle_no,
            "amount": amount,
            "payment_method": payment_method,
            "status": "CONFIRMED",
            "created_at": datetime.utcnow().isoformat(),
        }
        lot["available_slots"] -= 1
        self.parking_lots.put(lot_id, lot)
        self.bookings.put(booking["booking_id"], booking)
        lst = self.user_bookings.get(user_id) or []
        lst.append(booking["booking_id"])
        self.user_bookings.put(user_id, lst)
        self.undo_stack.push({"type": "book", "booking": booking, "prev_slots": lot["available_slots"] + 1})
        return booking

    def get_booking(self, booking_id: str) -> Optional[dict]:
        return self.bookings.get(booking_id)

    def bookings_for_user(self, user_id: str) -> list[dict]:
        ids = self.user_bookings.get(user_id) or []
        return [self.bookings.get(i) for i in ids if self.bookings.get(i)]

    def cancel_booking(self, user_id: str, booking_id: str) -> dict:
        b = self.bookings.get(booking_id)
        if not b or b["user_id"] != user_id:
            raise PermissionError("Not authorized")
        b["status"] = "CANCELLED"
        self.bookings.put(booking_id, b)
        lot = self.parking_lots.get(b["lot_id"])
        if lot:
            lot["available_slots"] += 1
            self.parking_lots.put(lot["lot_id"], lot)
        return b

    # -------------------- GEO GRAPH BUILD -------------------- #
    def build_geo_graph(self, max_edge_km: float = 5.0) -> None:
        lots = self.parking_lots.values()
        ids = [l["lot_id"] for l in lots]
        for i in range(len(ids)):
            a = self.parking_lots.get(ids[i])
            for j in range(i + 1, len(ids)):
                b = self.parking_lots.get(ids[j])
                d = _haversine_km(a["lat"], a["lon"], b["lat"], b["lon"])
                if d <= max_edge_km:
                    self.geo.add_edge(ids[i], ids[j], d)

    # -------------------- DEMO DATA -------------------- #
    def seed_demo_data(self) -> None:
        if self._seeded:
            return
        # demo users
        try:
            cust = self.add_user("Aarav Sharma", "aarav@example.com", "9999000001", "demo123", "customer")
        except ValueError:
            cust = self.users.get("aarav@example.com")
        try:
            owner = self.add_user("Priya Verma", "priya@example.com", "9999000002", "demo123", "owner")
        except ValueError:
            owner = self.users.get("priya@example.com")

        # demo lots
        demo_lots = [
            (owner["uid"], "Connaught Place Parking", "CP Outer Circle", "Connaught Place", "New Delhi", 28.6315, 77.2167, 40, 25, 60, "car", ["CCTV", "EV Charge"]),
            (owner["uid"], "Saket Metro Parking",     "Saket District Centre", "Saket",        "New Delhi", 28.5202, 77.2068, 30, 10, 45, "car", ["CCTV", "Valet"]),
            (owner["uid"], "MG Road Secure Lot",     "MG Road", "MG Road",       "Bengaluru",   12.9756, 77.6065, 50, 30, 55, "car", ["CCTV", "Wash"]),
            (owner["uid"], "Marine Drive Slots",     "Marine Drive", "Marine Drive", "Mumbai",     18.9430, 72.8234, 25, 12, 80, "car", ["CCTV", "EV Charge"]),
            (owner["uid"], "Park Street Hub",        "Park Street",   "Park Street", "Kolkata",     22.5535, 88.3517, 35, 20, 40, "car", ["CCTV"]),
            (owner["uid"], "Anna Nagar Two-Wheeler", "2nd Ave", "Anna Nagar",      "Chennai",     13.0843, 80.2105, 60, 55, 20, "bike", ["CCTV", "Helmet Stand"]),
        ]
        for spec in demo_lots:
            try:
                self.add_parking_lot(*spec)
            except Exception:
                pass

        self.build_geo_graph()
        self._seeded = True
