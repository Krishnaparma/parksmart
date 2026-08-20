"""Receipt renderer — HTML that prints cleanly as a PDF."""
from datetime import datetime


def render_receipt(booking: dict) -> str:
    """Return a self-contained, printable HTML receipt."""
    issued = datetime.utcnow().strftime("%d %b %Y, %H:%M UTC")
    return f"""<!doctype html>
<html><head><meta charset='utf-8'><title>Receipt {booking['booking_id']}</title>
<style>
  body{{font-family:Arial,sans-serif;background:#fff;color:#111;padding:32px;}}
  h1{{color:#0d6efd;}}
  .row{{display:flex;justify-content:space-between;margin:8px 0;}}
  .box{{border:1px solid #ddd;border-radius:8px;padding:16px;max-width:560px;margin:auto;}}
  .total{{font-size:1.4em;color:#198754;font-weight:bold;}}
  .stamp{{display:inline-block;border:2px solid #198754;color:#198754;
          padding:4px 12px;border-radius:6px;transform:rotate(-6deg);margin-top:16px;}}
</style></head>
<body>
<div class='box'>
  <h1>🅿️ ParkSmart — Payment Receipt</h1>
  <p><b>Booking ID:</b> {booking['booking_id']}<br>
     <b>Transaction ID:</b> {booking.get('transaction_id','—')}<br>
     <b>Issued:</b> {issued}</p>
  <hr>
  <div class='row'><span>Lot:</span><span>{booking['lot_name']}</span></div>
  <div class='row'><span>Address:</span><span>{booking['lot_address']}</span></div>
  <div class='row'><span>Vehicle No:</span><span>{booking['vehicle_no']}</span></div>
  <div class='row'><span>Duration:</span><span>{booking['hours']} hour(s)</span></div>
  <div class='row'><span>Payment Method:</span><span>{booking['payment_method'].upper()}</span></div>
  <hr>
  <div class='row total'><span>Total Paid</span><span>₹ {booking['amount']}</span></div>
  <div class='stamp'>PAID ✓</div>
  <p style='margin-top:32px;font-size:0.85em;color:#666;'>
    Thank you for using ParkSmart! Show this receipt at the parking gate for entry.
  </p>
</div>
</body></html>"""
