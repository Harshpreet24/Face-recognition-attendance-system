# Face Recognition Attendance System — OutriX AI Internship (Task 2)

## Tech Stack
- Python 3.10
- InsightFace (ArcFace model) — face detection + recognition
- OpenCV — webcam capture
- SQLite — attendance database
- Streamlit — live dashboard
- Gmail SMTP — unknown face email alerts

---

## Project Structure
```
attendance_system/
├── requirements.txt
├── database.py          # DB setup + all queries
├── email_alert.py       # Gmail alert for unknown faces
├── register_faces.py    # Step 1: register known faces
├── attendance_camera.py # Step 2: live webcam + logging
├── dashboard.py         # Step 3: Streamlit dashboard
├── known_faces/         # Add your photos here
├── snapshots/           # Auto-saved unknown face snapshots
└── attendance.db        # Auto-created SQLite database
```

---

## Setup

```bash
# 1. Create virtual environment (Python 3.10)
py -3.10 -m venv venv
venv\Scripts\activate

# 2. Install libraries
pip install -r requirements.txt
```

---

## Usage

### Step 1 — Add photos
```
known_faces/
    YourName/
        photo1.jpg
    FriendName/
        photo1.jpg
```

### Step 2 — Register faces
```bash
python register_faces.py
```

### Step 3 — Start camera + attendance logging
```bash
python attendance_camera.py
```
- Green box = recognised + logged
- Orange box = recognised (already logged today)
- Red box = unknown (alert sent)
- Press Q to quit, S to screenshot

### Step 4 — Open live dashboard
```bash
streamlit run dashboard.py
```
Opens at: http://localhost:8501

### Step 5 — Configure email alerts (optional)
Edit `email_alert.py`:
```python
SENDER_EMAIL    = "your_gmail@gmail.com"
SENDER_PASSWORD = "your_16_char_app_password"
RECEIVER_EMAIL  = "alert_receiver@gmail.com"
```
> Use Gmail App Password — not your normal password.
> Enable at: myaccount.google.com/apppasswords

---

## Features
| Feature | File |
|---|---|
| Face registration | register_faces.py |
| Live recognition | attendance_camera.py |
| Attendance DB | database.py |
| Email alerts | email_alert.py |
| Dashboard + CSV export | dashboard.py |
