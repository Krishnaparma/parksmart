# Deploy ParkSmart on Render.com — Permanent Free Hosting

## Step 1: Push code to GitHub

```bash
cd parking_app
git init
git add .
git commit -m "ParkSmart PWA ready for deploy"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/parksmart.git
git push -u origin main
```

(github pe pehle empty repo create karo `parksmart` naam se)

## Step 2: Deploy on Render

1. Go to **https://render.com** → Sign up FREE (GitHub se sign up karo)
2. Click **"New +"** → **"Web Service"**
3. Click **"Connect GitHub"** → Select your `parksmart` repo
4. Settings auto-fill ho jayenge (render.yaml ki wajah se):
   - **Name:** parksmart
   - **Runtime:** Python
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT`
   - **Plan:** Free
5. Click **"Create Web Service"**
6. Wait 2-3 minutes — build ho jayega

## Step 3: Get your permanent URL

Deploy complete hone pe Render aapko URL dega jaise:
**`https://parksmart-xxxx.onrender.com`**

Ye **PERMANENT** hai, kabhi expire nahi hoga! ✅

## Step 4: Share with anyone

Bas ye link WhatsApp/SMS pe bhejo:
> *"Chrome me kholo: https://parksmart-xxxx.onrender.com*
> *Phir � menu → Install App / Add to Home Screen*
> *App install ho jayega!"*

---

## ✅ Free Tier Details

- **Cost:** 100% FREE (no credit card needed)
- **Sleep:** Inactive hone pe 15 min me sleep ho jata hai (next visit pe auto-wake, 30 sec lag sakta hai)
- **Always-on:** Free plan me thoda sleep hota hai but link **kabhi expire nahi** hota
- **HTTPS:** Auto-enabled (PWA install ke liye zaroori)

## 💡 Avoid Sleep (Optional)

Free plan me 15 min inactivity ke baad sleep hota hai. Agar **bilkul always-on** chahiye toh:
- **UptimeRobot.com** se free ping set karo (5 min me ek request bhejta rahega, sleep nahi hoga)

## 🔄 To Update

GitHub pe push karo → Render auto-detect karke redeploy kar dega (2-3 min)
