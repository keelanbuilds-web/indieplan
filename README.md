# IndiePlan — Store & Product

## 📍 Store URL
**http://187.77.158.134:8082/** (port 8082 until domain is set up)

## 🎯 Product
Freelancer Client Manager — $24 Notion template

## ✅ What's Built

### Storefront
- [x] Product page with hero, features, preview, pricing, FAQ, CTA
- [x] IndiePlan logo + brand assets
- [x] Responsive design, mobile-friendly
- [x] Deployed on VPS at port 8082

### Notion Template Builder
- [x] Python script at `build_template.py`
- [x] Creates 8 linked databases with relations
- [x] Seeds sample data (clients, projects, tasks, invoices)
- [x] Run with: `uv run python3 build_template.py --token ntn_... --page PAGE_ID`

## 🔲 What Needs You

### 1. Stripe Account (10 mins)
1. Go to https://stripe.com and create an account
2. Get your **Publishable Key** (starts with `pk_live_`)
3. Send it to me — I'll wire it into the store

### 2. Notion Integration (5 mins)
1. Go to https://www.notion.so/my-integrations
2. Create a new integration, copy the token
3. Create a blank page in Notion, share it with your integration
4. Copy the page ID from the URL
5. Send both to me — I run the script and your template is built

### 3. Domain (optional, when ready)
1. Register `indieplan.co` (or your preferred domain) via Hostinger hPanel
2. Let me know and I'll point it at the store

## 📈 Marketing Plan

### Pinterest (organic, free)
- **Strategy:** 1 pin/day per product. SEO-optimised titles + descriptions
- **Keywords:** "Notion template freelancer", "client management Notion", "freelance workspace"
- **Format:** Vertical pins (1000×1500px) showing template screenshots
- **Scheduling:** n8n posts pins automatically via Pinterest API
- **Ready when you are:** I'll build the Pinterest board + scheduler after Stripe is live

### Outreach (your existing engine)
- **Target:** Small business leads you already scrape
- **Angle:** "How I organise my clients → here's the template I built"
- **Ready:** I'll write the sequence once the product is live

## 💻 Tech Stack
- **Storefront:** Static HTML + Tailwind CSS → Docker nginx
- **Payments:** Stripe Checkout (pending your account)
- **Delivery:** Stripe webhook → n8n → email (pending setup)
- **Scheduling:** n8n → Pinterest API (pending)
