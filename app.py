"""
Main Flask Application Entry Point
Parking Booking Marketplace
"""
from flask import Flask, render_template, redirect, url_for, session, flash
import os

# Import route blueprints
from auth import auth_bp
from parking_routes import parking_bp
from booking_routes import booking_bp
from owner_routes import owner_bp

# Import data layer (DSA-backed)
from data_store import DataStore

app = Flask(__name__)
app.secret_key = 'parking_marketplace_secret_key_2026'

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(parking_bp, url_prefix='/parking')
app.register_blueprint(booking_bp, url_prefix='/booking')
app.register_blueprint(owner_bp, url_prefix='/owner')


@app.route('/')
def home():
    """Landing page - shows public parking map and listings."""
    store = DataStore.get_instance()
    featured = store.get_featured_parking(limit=6)
    return render_template('home.html', featured=featured)


@app.route('/search')
def search():
    """Search parking by location / area / size / price."""
    store = DataStore.get_instance()
    query = {
        'area': request.args.get('area', ''),
        'city': request.args.get('city', ''),
        'min_slots': int(request.args.get('min_slots', 0)) if request.args.get('min_slots', '').isdigit() else 0,
        'max_price': float(request.args.get('max_price', 0)) if request.args.get('max_price', '') else 0,
        'vehicle_type': request.args.get('vehicle_type', ''),
    }
    results = store.search_parking(query)
    return render_template('search.html', results=results, query=query)


@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('home'))


@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(e):
    return render_template('500.html'), 500


from flask import request  # placed at bottom to avoid forward-ref issue


if __name__ == '__main__':
    # Pre-load demo data so the marketplace is non-empty on first run
    DataStore.get_instance().seed_demo_data()

    # Optional: public tunnel via ngrok (free) - uncomment after pip install pyngrok
    # from pyngrok import ngrok
    # ngrok.set_auth_token("YOUR_NGROK_TOKEN")
    # public_url = ngrok.connect(5000)
    # print(f"\n📱 Mobile App URL: {public_url}\n")

    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)
