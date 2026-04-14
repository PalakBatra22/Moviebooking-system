"""
populate_movie_db.py
Fills moviebooking_db with 5000+ realistic rows.

Run:  python populate_movie_db.py
Need: pip install mysql-connector-python faker
"""

import random
import mysql.connector
from faker import Faker
from datetime import date, timedelta, time

# ── CONFIG — change password to yours ──────────────────
DB_CONFIG = {
    "host":     "monorail.proxy.rlwy.net",
    "port":     52991,
    "user":     "root",
    "password": "yfPCOWCTDwawplmVzTveYjGmgzUUeWrR",
    "database": "railway"
}
# ────────────────────────────────────────────────────────

fake = Faker('en_IN')   # Indian locale for realistic names/cities

# Create tables on Railway MySQL
conn = mysql.connector.connect(**DB_CONFIG)
cursor_setup = conn.cursor()
cursor_setup.execute("""
CREATE TABLE IF NOT EXISTS movies (
    movie_id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(150) NOT NULL,
    genre VARCHAR(50),
    language VARCHAR(30),
    duration_mins INT,
    release_date DATE,
    rating DECIMAL(3,1)
)""")
cursor_setup.execute("""
CREATE TABLE IF NOT EXISTS theatres (
    theatre_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    city VARCHAR(50),
    total_seats INT
)""")
cursor_setup.execute("""
CREATE TABLE IF NOT EXISTS shows (
    show_id INT PRIMARY KEY AUTO_INCREMENT,
    movie_id INT,
    theatre_id INT,
    show_date DATE,
    show_time TIME,
    ticket_price DECIMAL(8,2),
    available_seats INT,
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id),
    FOREIGN KEY (theatre_id) REFERENCES theatres(theatre_id)
)""")
cursor_setup.execute("""
CREATE TABLE IF NOT EXISTS customers (
    customer_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15),
    city VARCHAR(50),
    joined_date DATE
)""")
cursor_setup.execute("""
CREATE TABLE IF NOT EXISTS bookings (
    booking_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT,
    show_id INT,
    seats_booked INT,
    total_amount DECIMAL(10,2),
    booking_date DATE,
    status ENUM('Confirmed','Cancelled','Pending') DEFAULT 'Confirmed',
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (show_id) REFERENCES shows(show_id)
)""")
conn.commit()
cursor_setup.close()
conn.close()
print("✅ Tables created on Railway MySQL!")

conn = mysql.connector.connect(**DB_CONFIG)
cursor = conn.cursor()
print("✅ Connected to Railway MySQL!\n")

# ── 1. MOVIES (50 rows) ─────────────────────────────────
movies_data = [
    # Bollywood
    ("Pathaan",           "Action",    "Hindi",  146, "2023-01-25", 7.8),
    ("Jawan",             "Action",    "Hindi",  169, "2023-09-07", 7.5),
    ("Animal",            "Crime",     "Hindi",  201, "2023-12-01", 6.9),
    ("Dunki",             "Drama",     "Hindi",  160, "2023-12-21", 6.5),
    ("Rocky Aur Rani",   "Romance",   "Hindi",  168, "2023-07-28", 7.2),
    ("Tu Jhoothi",        "Romance",   "Hindi",  158, "2023-03-08", 6.8),
    ("Bholaa",            "Action",    "Hindi",  143, "2023-03-30", 5.9),
    ("Adipurush",         "Mythology", "Hindi",  178, "2023-06-16", 3.5),
    ("OMG 2",             "Drama",     "Hindi",  156, "2023-08-11", 8.1),
    ("Dream Girl 2",      "Comedy",    "Hindi",  140, "2023-08-25", 6.2),
    ("Gadar 2",           "Action",    "Hindi",  170, "2023-08-11", 6.5),
    ("Tiger 3",           "Action",    "Hindi",  159, "2023-11-12", 6.0),
    ("Sam Bahadur",       "Biography", "Hindi",  150, "2023-12-01", 7.9),
    ("Merry Christmas",   "Thriller",  "Hindi",  130, "2024-01-12", 7.0),
    ("Fighter",           "Action",    "Hindi",  166, "2024-01-25", 6.4),
    # South Indian
    ("RRR",               "Action",    "Telugu", 187, "2022-03-25", 7.9),
    ("KGF Chapter 2",     "Action",    "Kannada",168, "2022-04-14", 8.2),
    ("Vikram",            "Action",    "Tamil",  174, "2022-06-03", 7.8),
    ("Ponniyin Selvan",   "History",   "Tamil",  167, "2022-09-30", 7.5),
    ("PS-2",              "History",   "Tamil",  170, "2023-04-28", 7.3),
    ("Leo",               "Action",    "Tamil",  164, "2023-10-19", 6.8),
    ("Jailer",            "Action",    "Tamil",  168, "2023-08-10", 7.2),
    ("Salaar",            "Action",    "Telugu", 158, "2023-12-22", 6.5),
    ("HanuMan",           "Superhero", "Telugu", 156, "2024-01-12", 8.3),
    ("Kalki 2898 AD",     "SciFi",     "Telugu", 181, "2024-05-09", 7.8),
    # Hollywood
    ("Avengers Endgame",  "Action",    "English",181, "2019-04-26", 8.4),
    ("Top Gun Maverick",  "Action",    "English",130, "2022-05-27", 8.3),
    ("Avatar 2",          "SciFi",     "English",192, "2022-12-16", 7.6),
    ("Oppenheimer",       "Biography", "English",180, "2023-07-21", 8.9),
    ("Barbie",            "Comedy",    "English",114, "2023-07-21", 6.9),
    ("Guardians 3",       "Action",    "English",150, "2023-05-05", 7.9),
    ("John Wick 4",       "Action",    "English",169, "2023-03-24", 7.7),
    ("Mission Impossible","Action",    "English",163, "2023-07-12", 7.8),
    ("Dune Part 2",       "SciFi",     "English",166, "2024-03-01", 8.7),
    ("Deadpool 3",        "Action",    "English",127, "2024-07-26", 8.1),
    # Thriller / Horror
    ("Scream VI",         "Horror",    "English",122, "2023-03-10", 6.5),
    ("Evil Dead Rise",    "Horror",    "English",96,  "2023-04-21", 6.5),
    ("The Nun 2",         "Horror",    "English",110, "2023-09-08", 5.3),
    ("Five Nights",       "Horror",    "English",110, "2023-10-27", 5.4),
    ("Talk to Me",        "Horror",    "English",95,  "2023-07-28", 7.1),
    # Animation / Family
    ("Spider-Man ATV",    "Animation", "English",117, "2023-06-02", 8.6),
    ("Elemental",         "Animation", "English",101, "2023-06-16", 6.8),
    ("The Little Mermaid","Musical",   "English",135, "2023-05-26", 6.3),
    ("Wish",              "Animation", "English",95,  "2023-11-22", 5.8),
    ("Migration",         "Animation", "English",83,  "2023-12-22", 6.5),
    # Drama
    ("Killers of Flower", "Drama",     "English",206, "2023-10-20", 7.7),
    ("Past Lives",        "Romance",   "English",106, "2023-06-02", 7.9),
    ("Poor Things",       "Fantasy",   "English",141, "2023-12-08", 8.0),
    ("The Zone of Int",   "Drama",     "English",105, "2024-01-19", 7.4),
    ("American Fiction",  "Comedy",    "English",115, "2023-12-15", 7.4),
]

cursor.executemany(
    "INSERT INTO movies (title, genre, language, duration_mins, release_date, rating) VALUES (%s,%s,%s,%s,%s,%s)",
    movies_data
)
conn.commit()
print(f"✅ Inserted {len(movies_data)} movies")

# ── 2. THEATRES (30 rows) ───────────────────────────────
theatre_chains = ["PVR", "INOX", "Cinepolis", "Carnival", "Miraj"]
indian_cities   = [
    "Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad",
    "Pune", "Kolkata", "Ahmedabad", "Jaipur", "Lucknow"
]
areas = ["City Center", "Mall Road", "Downtown", "Sector 18",
         "Phoenix Mall", "Forum Mall", "Nexus Mall", "Orion Mall",
         "Lulu Mall", "Pacific Mall"]

theatres_data = []
for i in range(30):
    chain   = random.choice(theatre_chains)
    city    = random.choice(indian_cities)
    area    = random.choice(areas)
    name    = f"{chain} {area} {city}"
    seats   = random.choice([150, 200, 250, 300, 350, 400])
    theatres_data.append((name, city, seats))

cursor.executemany(
    "INSERT INTO theatres (name, city, total_seats) VALUES (%s,%s,%s)",
    theatres_data
)
conn.commit()
print(f"✅ Inserted {len(theatres_data)} theatres")

# ── 3. SHOWS (500 rows) ─────────────────────────────────
cursor.execute("SELECT movie_id FROM movies")
movie_ids = [r[0] for r in cursor.fetchall()]

cursor.execute("SELECT theatre_id, total_seats FROM theatres")
theatre_rows = cursor.fetchall()

show_times  = [time(9,0), time(11,30), time(14,0), time(16,30), time(19,0), time(21,30)]
prices      = [149, 199, 249, 299, 349, 399]

shows_data = []
start_date = date(2023, 1, 1)
for _ in range(500):
    movie_id                 = random.choice(movie_ids)
    theatre_id, total_seats  = random.choice(theatre_rows)
    show_date                = start_date + timedelta(days=random.randint(0, 540))
    show_time                = random.choice(show_times)
    ticket_price             = random.choice(prices)
    available_seats          = random.randint(0, total_seats)
    shows_data.append((movie_id, theatre_id, show_date, show_time, ticket_price, available_seats))

cursor.executemany(
    "INSERT INTO shows (movie_id, theatre_id, show_date, show_time, ticket_price, available_seats) VALUES (%s,%s,%s,%s,%s,%s)",
    shows_data
)
conn.commit()
print(f"✅ Inserted {len(shows_data)} shows")

# ── 4. CUSTOMERS (500 rows) ─────────────────────────────
customers_data = []
for _ in range(500):
    name        = fake.name()
    email       = fake.unique.email()
    phone       = "9" + str(random.randint(100000000, 999999999))
    city        = random.choice(indian_cities)
    joined_date = fake.date_between(start_date=date(2020,1,1), end_date=date(2024,12,31))
    customers_data.append((name, email, phone, city, joined_date))

cursor.executemany(
    "INSERT INTO customers (name, email, phone, city, joined_date) VALUES (%s,%s,%s,%s,%s)",
    customers_data
)
conn.commit()
print(f"✅ Inserted {len(customers_data)} customers")

# ── 5. BOOKINGS (4000+ rows) ────────────────────────────
cursor.execute("SELECT customer_id FROM customers")
customer_ids = [r[0] for r in cursor.fetchall()]

cursor.execute("SELECT show_id, ticket_price FROM shows")
show_rows = cursor.fetchall()

statuses = ["Confirmed", "Confirmed", "Confirmed", "Cancelled", "Pending"]

bookings_data = []
for _ in range(4000):
    customer_id              = random.choice(customer_ids)
    show_id, ticket_price    = random.choice(show_rows)
    seats_booked             = random.randint(1, 6)
    total_amount             = round(seats_booked * float(ticket_price), 2)
    booking_date             = fake.date_between(start_date=date(2023,1,1), end_date=date(2024,12,31))
    status                   = random.choice(statuses)
    bookings_data.append((customer_id, show_id, seats_booked, total_amount, booking_date, status))

cursor.executemany(
    "INSERT INTO bookings (customer_id, show_id, seats_booked, total_amount, booking_date, status) VALUES (%s,%s,%s,%s,%s,%s)",
    bookings_data
)
conn.commit()
print(f"✅ Inserted {len(bookings_data)} bookings")

# ── SUMMARY ─────────────────────────────────────────────
print("\n📊 Final row counts:")
for table in ["movies", "theatres", "shows", "customers", "bookings"]:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"   {table:12s} → {count:,} rows")

total = 50 + 30 + 500 + 500 + 4000
print(f"\n   TOTAL ROWS  → {total:,} rows ✅")

cursor.close()
conn.close()
print("\nDone! Your moviebooking_db is fully populated.")

