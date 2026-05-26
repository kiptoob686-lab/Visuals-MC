from flask import Flask, render_template, request, redirect, flash, session
from datetime import datetime
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'mc_visuals_secret_2026'

DATABASE = 'database.db'


def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            event_date TEXT NOT NULL,
            service_type TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    ''')

    conn.commit()
    conn.close()


init_db()

@app.route('/')
def home():
    return render_template('index.html')


@app.route('/book', methods=['POST'])
def book():
    name = request.form.get('name')
    phone = request.form.get('phone')
    event_date = request.form.get('event_date')
    service_type = request.form.get('service_type')

    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO bookings (
            name,
            phone,
            event_date,
            service_type,
            created_at
        ) VALUES (?, ?, ?, ?, ?)
    ''', (
        name,
        phone,
        event_date,
        service_type,
        created_at
    ))

    conn.commit()
    conn.close()

    flash('Booking request submitted successfully!')
    return redirect('/')


@app.route('/login')
def login_page():
    return render_template('login.html')


@app.route('/admin_login', methods=['POST'])
def admin_login():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()

    ADMIN_USERNAME = 'admin'
    ADMIN_PASSWORD = '2026'

    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        session['admin'] = True
        flash('Welcome Admin!')
        return redirect('/dashboard')
    else:
        session.clear()
        flash('Invalid login credentials.')
        return redirect('/login')


@app.route('/dashboard')
def dashboard():
    if not session.get('admin'):
        return redirect('/login')

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute('''
        SELECT * FROM bookings
        ORDER BY id DESC
    ''')

    bookings = cursor.fetchall()
    conn.close()

    return render_template('dashboard.html', bookings=bookings)


@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.')
    return redirect('/')


@app.route('/contact-us')
def contact_us():
    flash("Welcome! Do you wish to leave questions for us?")
    return render_template('contact.html')


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
