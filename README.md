# Smart-VenueFinder

**Smart-VenueFinder** is a modern, full-stack web application designed to streamline the venue booking process for both customers and venue owners. It features an integrated AI-powered assistant (VenueBot) that helps users compare venues, check availability, and find the perfect event space using natural language.

---

## 🚀 Features

### For Customers
* **AI VenueBot:** Chat with our Groq-powered AI assistant to instantly find, compare, and get recommendations for venues based on your specific requirements.
* **Real-Time Booking:** Browse available venues, select specific time slots (Morning, Evening, Full-Day), and book instantly.
* **Detailed Venue Profiles:** View high-quality images, capacity limits, pricing, and facility lists (e.g., WiFi, Catering, Parking) before booking.
* **Customer Dashboard:** Manage upcoming bookings, track payment statuses, and review your event history.

### For Venue Owners
* **Owner Dashboard:** A centralized control panel to manage venue listings, track revenue, and monitor booking requests.
* **Real-Time Notifications:** Instantly receive alerts when a customer requests a booking for your venue.
* **Media Management:** Easily upload and manage venue photography through our Cloudinary integration.

---

## 🛠 Tech Stack

**Frontend (Client)**
* **Framework:** React.js + Vite
* **Styling:** Vanilla CSS / Modern UI Design
* **State Management:** React Context API
* **Deployment:** Vercel

**Backend (API & AI)**
* **Framework:** Python / Flask
* **Database:** PostgreSQL (Supabase)
* **AI Integration:** Groq API (LLM for VenueBot)
* **Real-Time WebSockets:** Flask-SocketIO (Threading mode)
* **Media Storage:** Cloudinary
* **Deployment:** Hugging Face Spaces

---

## 📂 Project Structure

This monorepo contains the complete application suite:

```text
Smart-VenueFinder/
├── frontend/          # React.js web application
└── backend/           # Flask API, WebSockets, and AI logic
```

---

## ⚙️ Local Development Setup

To run this project locally, you will need to start both the frontend and backend servers.

### 1. Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
```
**Environment Variables:** Create a `.env` file in the `backend` directory:
```env
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_key
DATABASE_URL=your_postgres_connection_string
GROQ_API_KEY=your_groq_api_key
CLOUDINARY_URL=your_cloudinary_url
CORS_ORIGINS=http://localhost:5173
```
**Start the API:**
```bash
python app.py
# Server runs on http://localhost:5000
```

### 2. Frontend Setup
```bash
cd frontend
npm install
```
**Environment Variables:** Create a `.env` file in the `frontend` directory:
```env
VITE_API_URL=http://localhost:5000
```
**Start the Client:**
```bash
npm run dev
# App runs on http://localhost:5173
```

---

## 🤝 Contributing
Contributions, issues, and feature requests are welcome! Feel free to check the issues page.

## 📝 License
This project is licensed under the MIT License.
