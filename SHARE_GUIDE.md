# 📱 ParkSmart PWA - Mobile App Guide

## ✅ PWA Setup Complete!

Your Flask app is now a **Progressive Web App (PWA)** — installs like a native app on mobile!

---

## 🚀 Step 1: Run the App

```bash
cd parking_app
pip install flask
python app.py
```

App will start at: `http://localhost:5000`

---

## � Step 2: Get a Public Link (2 Months Free)

### Option A: **localtunnel** (No signup, instant)
```bash
npm install -g localtunnel
lt --port 5000
```
Copy the URL (e.g. `https://random-name.loca.lt`) and share it.

### Option B: **ngrok** (Best for 2 months)
1. Sign up free: https://dashboard.ngrok.com/signup
2. Copy your authtoken
3. Install: `pip install pyngrok`
4. Uncomment the ngrok lines in `app.py` and paste your token
5. Run `python app.py` — public URL prints automatically

### Option C: **Cloud Deploy (Permanent)**
Deploy on **Render.com** (free tier) for a permanent link:
- Push code to GitHub
- Go to render.com → New Web Service → Connect repo
- Build: `pip install -r requirements.txt`
- Start: `python app.py`
- Free link like `https://parksmart.onrender.com`

---

## 📱 Step 3: Install on Mobile

**Android (Chrome):**
1. Open the link in Chrome
2. Tap menu (⋮) → "Add to Home screen" or "Install app"
3. App icon appears! ✅

**iPhone (Safari):**
1. Open the link in Safari
2. Tap Share button → "Add to Home Screen"
3. App icon appears! ✅

---

## � Features Working

- ✅ Installable on Android & iOS
- ✅ Offline support (cached pages work without internet)
- ✅ 60-day cache (2 months!)
- ✅ Mobile responsive design
- ✅ Standalone mode (no browser bar)
- ✅ Custom theme color & icon

---

## 🔄 To Update App

When you change code:
1. Stop server, restart `python app.py`
2. Users must clear cache or uninstall+reinstall the PWA to see changes

---

## 💡 Tips

- **HTTPS required** for PWA install (localtunnel/ngrok provide this automatically)
- **Cache lasts 60 days** — after that, app will need internet to refresh
- **Share the link** via WhatsApp/SMS — they install it instantly
