# Venue Booking System

This is a Venue Booking web application built with Flask and MySQL.

## Prerequisites

- Python 3.x
- MySQL Server

## Setup and Installation

### 1. Set up the Database
1. Start your local MySQL server.
2. Log in to your MySQL client and create the database:
   ```sql
   CREATE DATABASE venue_booking_db;
   ```
3. Import the schema provided in the `database` folder:
   ```bash
   mysql -u root -p venue_booking_db < database/venue_booking_schema.sql
   ```
4. Verify your database connection settings in `backend/db.py`. Ensure the `DB_PASS` and other credentials match your local MySQL configuration.

### 2. Set up the Virtual Environment
Open your terminal in the root directory of the project and run:

```bash
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
With your virtual environment active, install the required packages:

```bash
pip install -r requirements.txt
```

### 4. Run the Application
Start the Flask application by running `app.py` from the `backend` folder:

```bash
python backend/app.py
```

The application will start in debug mode on `http://127.0.0.1:8000/`. Open this URL in your web browser to access the application.
