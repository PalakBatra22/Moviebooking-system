"""
app.py - Movie Ticket Booking System (Flask Web App)
Deploy on Vercel | DB: Railway MySQL
"""

from flask import Flask, render_template, request, redirect, url_for
import mysql.connector
from datetime import date
import os

app = Flask(__name__)

DB_CONFIG = {
    "host":     os.environ.get("DB_HOST", "monorail.proxy.rlwy.net"),
    "port":     int(os.environ.get("DB_PORT", 52991)),
    "user":     os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", "yfPCOWCTDwawplmVzTveYjGmgzUUeWrR"),
    "database": os.environ.get("DB_NAME", "railway")
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)


# ── DASHBOARD ──────────────────────────────────────────────
@app.route('/')
def dashboard():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) as c FROM movies")
    total_movies = cursor.fetchone()['c']
    cursor.execute("SELECT COUNT(*) as c FROM customers")
    total_customers = cursor.fetchone()['c']
    cursor.execute("SELECT COUNT(*) as c FROM bookings WHERE status='Confirmed'")
    total_bookings = cursor.fetchone()['c']
    cursor.execute("SELECT IFNULL(SUM(total_amount),0) as r FROM bookings WHERE status='Confirmed'")
    total_revenue = cursor.fetchone()['r']
    cursor.execute("SELECT COUNT(*) as c FROM shows")
    total_shows = cursor.fetchone()['c']
    cursor.execute("SELECT COUNT(*) as c FROM theatres")
    total_theatres = cursor.fetchone()['c']

    # Recent bookings
    cursor.execute("""
        SELECT b.booking_id, c.name as customer, m.title as movie,
               s.show_date, b.seats_booked, b.total_amount, b.status
        FROM bookings b
        JOIN customers c ON b.customer_id = c.customer_id
        JOIN shows s     ON b.show_id = s.show_id
        JOIN movies m    ON s.movie_id = m.movie_id
        ORDER BY b.booking_id DESC LIMIT 10
    """)
    recent_bookings = cursor.fetchall()

    # Chart 1 — Bookings by status (doughnut)
    cursor.execute("SELECT status, COUNT(*) as count FROM bookings GROUP BY status")
    rows = cursor.fetchall()
    status_labels = [r['status'] for r in rows]
    status_data   = [r['count'] for r in rows]

    # Chart 2 — Revenue by genre (bar)
    cursor.execute("""
        SELECT m.genre, ROUND(SUM(b.total_amount)/100000, 2) as rev
        FROM bookings b
        JOIN shows s  ON b.show_id = s.show_id
        JOIN movies m ON s.movie_id = m.movie_id
        WHERE b.status='Confirmed'
        GROUP BY m.genre ORDER BY rev DESC LIMIT 8
    """)
    rows = cursor.fetchall()
    genre_labels  = [r['genre'] for r in rows]
    genre_revenue = [float(r['rev']) for r in rows]

    # Chart 3 — Monthly booking trend (line)
    cursor.execute("""
        SELECT MONTH(booking_date) as m,
               SUM(CASE WHEN status='Confirmed' THEN 1 ELSE 0 END) as confirmed,
               SUM(CASE WHEN status='Cancelled' THEN 1 ELSE 0 END) as cancelled
        FROM bookings WHERE YEAR(booking_date)=2023
        GROUP BY MONTH(booking_date) ORDER BY m
    """)
    rows = cursor.fetchall()
    mnames = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
    trend_labels    = [mnames[r['m']-1] for r in rows]
    trend_confirmed = [r['confirmed'] for r in rows]
    trend_cancelled = [r['cancelled'] for r in rows]

    # Chart 4 — Top movies by bookings (horizontal bar)
    cursor.execute("""
        SELECT m.title, COUNT(b.booking_id) as total
        FROM bookings b
        JOIN shows s  ON b.show_id = s.show_id
        JOIN movies m ON s.movie_id = m.movie_id
        WHERE b.status='Confirmed'
        GROUP BY m.movie_id ORDER BY total DESC LIMIT 8
    """)
    rows = cursor.fetchall()
    movies_labels = [r['title'] for r in rows]
    movies_data   = [r['total'] for r in rows]

    cursor.close()
    conn.close()

    return render_template('dashboard.html',
        total_movies=total_movies, total_customers=total_customers,
        total_bookings=total_bookings, total_revenue=total_revenue,
        total_shows=total_shows, total_theatres=total_theatres,
        recent_bookings=recent_bookings,
        status_labels=status_labels, status_data=status_data,
        genre_labels=genre_labels, genre_revenue=genre_revenue,
        trend_labels=trend_labels, trend_confirmed=trend_confirmed,
        trend_cancelled=trend_cancelled,
        movies_labels=movies_labels, movies_data=movies_data,
    )


# ── MOVIES ─────────────────────────────────────────────────
@app.route('/movies')
def movies():
    q = request.args.get('q', '')
    genre = request.args.get('genre', '')
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    query = "SELECT * FROM movies WHERE 1=1"
    params = []
    if q:
        query += " AND (title LIKE %s OR genre LIKE %s OR language LIKE %s)"
        params += [f'%{q}%', f'%{q}%', f'%{q}%']
    if genre:
        query += " AND genre=%s"
        params.append(genre)
    query += " ORDER BY rating DESC"
    cursor.execute(query, params)
    movie_list = cursor.fetchall()
    cursor.execute("SELECT DISTINCT genre FROM movies ORDER BY genre")
    genres = [r['genre'] for r in cursor.fetchall()]
    cursor.close(); conn.close()
    return render_template('movies.html', movies=movie_list, genres=genres, q=q, selected_genre=genre)

@app.route('/movies/add', methods=['POST'])
def add_movie():
    d = request.form
    conn = get_db(); cursor = conn.cursor()
    cursor.execute("INSERT INTO movies (title,genre,language,duration_mins,release_date,rating) VALUES (%s,%s,%s,%s,%s,%s)",
        (d['title'],d['genre'],d['language'],d['duration_mins'],d['release_date'],d['rating']))
    conn.commit(); cursor.close(); conn.close()
    return redirect(url_for('movies'))

@app.route('/movies/delete/<int:movie_id>', methods=['POST'])
def delete_movie(movie_id):
    conn = get_db(); cursor = conn.cursor()
    cursor.execute("DELETE FROM movies WHERE movie_id=%s", (movie_id,))
    conn.commit(); cursor.close(); conn.close()
    return redirect(url_for('movies'))


# ── THEATRES ───────────────────────────────────────────────
@app.route('/theatres')
def theatres():
    q = request.args.get('q', '')
    conn = get_db(); cursor = conn.cursor(dictionary=True)
    if q:
        cursor.execute("SELECT * FROM theatres WHERE name LIKE %s OR city LIKE %s", (f'%{q}%',f'%{q}%'))
    else:
        cursor.execute("SELECT * FROM theatres ORDER BY theatre_id DESC")
    theatre_list = cursor.fetchall()
    cursor.close(); conn.close()
    return render_template('theatres.html', theatres=theatre_list, q=q)

@app.route('/theatres/add', methods=['POST'])
def add_theatre():
    d = request.form; conn = get_db(); cursor = conn.cursor()
    cursor.execute("INSERT INTO theatres (name,city,total_seats) VALUES (%s,%s,%s)",
        (d['name'],d['city'],d['total_seats']))
    conn.commit(); cursor.close(); conn.close()
    return redirect(url_for('theatres'))


# ── BOOKINGS ───────────────────────────────────────────────
@app.route('/bookings')
def bookings():
    status = request.args.get('status', 'All')
    conn = get_db(); cursor = conn.cursor(dictionary=True)
    q = """SELECT b.booking_id, c.name as customer, m.title as movie,
               s.show_date, s.show_time, b.seats_booked, b.total_amount,
               b.booking_date, b.status
        FROM bookings b
        JOIN customers c ON b.customer_id=c.customer_id
        JOIN shows s     ON b.show_id=s.show_id
        JOIN movies m    ON s.movie_id=m.movie_id"""
    if status != 'All':
        cursor.execute(q + " WHERE b.status=%s ORDER BY b.booking_id DESC LIMIT 200", (status,))
    else:
        cursor.execute(q + " ORDER BY b.booking_id DESC LIMIT 200")
    booking_list = cursor.fetchall()
    cursor.execute("SELECT status, COUNT(*) as count FROM bookings GROUP BY status")
    status_counts = {r['status']: r['count'] for r in cursor.fetchall()}
    cursor.close(); conn.close()
    return render_template('bookings.html', bookings=booking_list,
                           status_counts=status_counts, selected_status=status)

@app.route('/bookings/add', methods=['POST'])
def add_booking():
    d = request.form
    try:
        conn = get_db(); cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT ticket_price FROM shows WHERE show_id=%s", (d['show_id'],))
        row = cursor.fetchone()
        if not row: return "Show not found", 400
        seats = int(d['seats_booked'])
        total = seats * float(row['ticket_price'])
        c2 = conn.cursor()
        c2.execute("INSERT INTO bookings (customer_id,show_id,seats_booked,total_amount,booking_date,status) VALUES (%s,%s,%s,%s,%s,%s)",
            (d['customer_id'], d['show_id'], seats, total, date.today(), d['status']))
        conn.commit(); cursor.close(); c2.close(); conn.close()
    except Exception as e:
        return str(e), 400
    return redirect(url_for('bookings'))


# ── CUSTOMERS ──────────────────────────────────────────────
@app.route('/customers')
def customers():
    q = request.args.get('q', '')
    conn = get_db(); cursor = conn.cursor(dictionary=True)
    if q:
        cursor.execute("SELECT * FROM customers WHERE name LIKE %s OR city LIKE %s OR email LIKE %s",
                       (f'%{q}%',f'%{q}%',f'%{q}%'))
    else:
        cursor.execute("SELECT * FROM customers ORDER BY customer_id DESC LIMIT 200")
    customer_list = cursor.fetchall()
    cursor.close(); conn.close()
    return render_template('customers.html', customers=customer_list, q=q)


app = app