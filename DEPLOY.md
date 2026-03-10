# Vera — Deployment Guide

## Deploy to Render.com (Free, ~3 minutes)

### Step 1 — Push this folder to GitHub
```bash
git init
git add .
git commit -m "vera web deployment"
git remote add origin https://github.com/YOUR_USERNAME/vera-web.git
git push -u origin main
```

### Step 2 — Create Render service
1. Go to https://render.com → **New → Web Service**
2. Connect your GitHub repo
3. Render auto-detects `render.yaml` — click **Apply**

### Step 3 — Set your API key
In Render dashboard → **Environment** tab:
```
GROQ_API_KEY = your_groq_api_key_here
```

### Step 4 — Deploy
Click **Deploy**. In ~2 minutes you get a live URL like:
`https://vera-voc-agent.onrender.com`

Share that link — anyone with it can use Vera immediately.

---

## Customize Products
To change which products are being analyzed, update these env vars in Render:
```
PRODUCT_A_ID     = your_product_a_id
PRODUCT_A_NAME   = Your Product A Name
PRODUCT_B_ID     = your_product_b_id
PRODUCT_B_NAME   = Your Product B Name
```

The DB auto-seeds with sample data on first boot. When scraping is ready,
pipe real reviews into the SQLite DB and redeploy.

---

## Local Dev
```bash
pip install -r requirements.txt
cp .env.example .env      # add your GROQ_API_KEY
uvicorn app:app --reload
```
Visit http://localhost:8000
