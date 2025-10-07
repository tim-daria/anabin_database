import requests
import sqlite3
import time
import os
from tqdm import tqdm

DB_NAME = "anabin.db"
LIMIT = 50  # number of degrees per page

#check if database file exists

if not os.path.exists(DB_NAME):
    print(f"⚠️ Database file {DB_NAME} not found!")
else:
    print(f"✅ Database file found: {DB_NAME}")
# -----------------------
# Create the table in database
# -----------------------
def create_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS degrees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        country TEXT,
        name TEXT,
        equivalence TEXT
    )
    """)
    conn.commit()
    conn.close()

# -----------------------
# Save a degree to the database
# -----------------------
def save_to_db(degree):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO degrees (country, name, equivalence)
    VALUES (?, ?, ?)
    """, (
        degree.get("country"),
        degree.get("name"),
        degree.get("equivalence")
    ))
    conn.commit()
    conn.close()

# -----------------------
# Process JSON from API
# -----------------------
def process_degree(deg: dict):
    name = deg.get("nameShort")

    eq_list = deg.get("equivalences", [])
    if isinstance(eq_list, list) and len(eq_list) > 0:
        equivalence = eq_list[0].get("equivalenceClass", None)
    else:
        equivalence = "---"
    country = deg.get("country", {}).get("nameShort")

    return {
        "country": country,
        "name": name,
        "equivalence": equivalence
    }

# -----------------------
# Fetch all degrees for a given country_oid
# -----------------------
def fetch_all_degrees(country_oid, country_name):
    offset = 0
    total = 0
    while True:
        url = (
            "https://anabin.kmk.org/api/public/degree?"
            f"sort={{\"nameShort\":1}}&"
            f"filter={{\"$and\":[{{\"$or\":[{{\"country\":{{\"$oid\":\"{country_oid}\"}}}}]}}]}}&"
            f"limit={LIMIT}&offset={offset}&search=&reference=true"
        )

        headers = {"User-Agent": "Mozilla/5.0"}

        response = requests.get(url, headers=headers)
        if response.status_code != 200:
            print(f"❌ Error fetching data for {country_name}: {response.status_code}")
            break

        try:
            degrees = response.json()
        except Exception as e:
            print(f"⚠️ Failed to parse JSON for {country_name}: {e}")
            break

        if not degrees:
            print(f"✅ Done: {country_name} ({total} degrees loaded)")
            break

        for deg in degrees:
            processed = process_degree(deg)
            save_to_db(processed)
            total += 1

        offset += LIMIT
        print(f"{country_name}: {total} degrees loaded so far...")
        time.sleep(1)

# -----------------------
# Check if country already exists in database
# -----------------------
def country_exists(country_name):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM degrees WHERE country = ? LIMIT 1", (country_name,))
    result = cursor.fetchone()
    conn.close()
    return result is not None

# -----------------------
# Fetch all countries
# -----------------------
def fetch_all_countries():
    url = "https://anabin.kmk.org/api/public/country?sort={\"nameShort\":1}"
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    countries = response.json()
    # JSON here — a list, so we are just iterating
    return [{"name": c["nameShort"], "oid": c["_id"]} for c in countries]

# -----------------------
# Main
# -----------------------
if __name__ == "__main__":
    create_db()
    countries = fetch_all_countries()
    print(f"🌍 Found {len(countries)} countries")

    for c in tqdm(countries, desc="Scraping countries"):
        if country_exists(c["name"]):
            print(f"⏩ Skipping {c['name']} (already in database)")
            continue
        print(f"\n=== Scraping {c['name']} ===")
        fetch_all_degrees(c["oid"], c["name"])
        time.sleep(2)
