# 📊 DataSaathi — AI-Powered Business Intelligence for Indian SMBs

DataSaathi is a web-based BI tool that helps Indian small & medium businesses
analyze sales data, get AI-powered insights, and receive WhatsApp alerts.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd datasaathi
pip install -r requirements.txt
```

### 2. Start the Flask Backend (optional — used for API endpoints)

```bash
python flask_api.py
```

The API will run at `http://localhost:5050`.

### 3. Start the Streamlit App

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`.

### 4. Upload Data

- Click **"📤 Upload & Analyze"** in the sidebar
- Upload a CSV/Excel file **or** click **"Load Sample Data"**
- The dashboard and charts will render automatically

---

## 🔑 Getting a Free Gemini API Key

1. Go to [https://ai.google.dev](https://ai.google.dev)
2. Sign in with your Google account
3. Click **"Get API Key"**
4. Click **"Create API Key"**
5. Copy the key and paste it in the DataSaathi sidebar under **"Gemini API Key"**

> The free tier gives ~60 requests/minute — more than enough for testing.

---

## 📱 Setting Up Twilio WhatsApp Sandbox (Free)

1. Create a free account at [twilio.com/try-twilio](https://www.twilio.com/try-twilio)
2. In Twilio Console, go to **Messaging → Try it out → Send a WhatsApp message**
3. Follow instructions to join the sandbox:
   - Send `join <your-sandbox-keyword>` to the Twilio WhatsApp number shown
4. Copy your **Account SID** and **Auth Token** from the Console Dashboard
5. In DataSaathi sidebar:
   - Paste the Account SID
   - Paste the Auth Token
   - Enter your WhatsApp number with country code (e.g., `+919876543210`)

> ⚠️ The sandbox expires after 72 hours of inactivity — rejoin by sending the join message again.

---

## 📁 Project Structure

```
datasaathi/
├── app.py            # Main Streamlit frontend
├── flask_api.py      # Flask REST API backend
├── gemini.py         # Google Gemini AI integration
├── whatsapp.py       # Twilio WhatsApp messaging
├── database.py       # SQLite database operations
├── sample_data.csv   # Sample Indian SMB sales data (30 rows)
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📤 File Upload | CSV & Excel with auto column detection |
| 📊 Auto Dashboard | Revenue metrics, bar & line charts |
| 🤖 AI Insights | 3–5 bullet insights via Gemini |
| 💬 Chat Box | Ask questions about your data |
| 🇮🇳 Hindi Mode | Toggle AI responses to Hindi |
| 📱 WhatsApp | Send summary alerts via Twilio |
| 📜 History | Past uploads with week-over-week comparison |
