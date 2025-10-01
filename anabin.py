import requests
import sqlite3
import time
from tqdm import tqdm

DB_NAME = "anabin2.db"
LIMIT = 50  # number of universities per page

# -----------------------
# Create the database
# -----------------------
def create_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS universities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        alt_names TEXT,
        status TEXT,
        city TEXT,
        country TEXT
    )
    """)
    conn.commit()
    conn.close()

# -----------------------
# Save a university to the database
# -----------------------
def save_to_db(university):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO universities (name, alt_names, status, city, country)
    VALUES (?, ?, ?, ?, ?)
    """, (
        university.get("name"),
        university.get("alt_names"),
        university.get("status"),
        university.get("city"),
        university.get("country")
    ))
    conn.commit()
    conn.close()

# -----------------------
# Process JSON from API
# -----------------------
def process_institution(inst: dict):
    name = inst.get("nameShort")
    alt_names = []

    if inst.get("nameGerman"):
        alt_names.append(inst["nameGerman"])

    for alt in inst.get("alternativeNames", []):
        if alt.get("nameShort"):
            alt_names.append(alt["nameShort"])

    if inst.get("parent") and inst["parent"].get("nameShort"):
        alt_names.append(inst["parent"]["nameShort"])

    if inst.get("institutionType") is not None:
        status_data = inst["institutionType"].get("status")
        if status_data is not None:
            status = status_data.get("nameShort")
        else:
            status = "---"
    else:
        status = "---"
    if inst.get("location") is not None:
        city = inst.get("location", {}).get("originName")
    else:
        city = "---"
    country = inst.get("country", {}).get("nameShort")

    return {
        "name": name,
        "alt_names": "; ".join(alt_names) if alt_names else None,
        "status": status,
        "city": city,
        "country": country
    }

# -----------------------
# Fetch all institutions for a given country_oid
# -----------------------
def fetch_all_institutions(country_oid, country_name):
    offset = 0
    total = 0
    while True:
        url = (
            "https://anabin.kmk.org/api/public/institution?"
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
            institutions = response.json()
        except Exception as e:
            print(f"⚠️ Failed to parse JSON for {country_name}: {e}")
            break

        if not institutions:
            print(f"✅ Done: {country_name} ({total} universities loaded)")
            break

        for inst in institutions:
            # processed = process_institution(inst)
            # if not university_exists(processed):
            #     save_to_db(processed)
            #     total += 1
            #     new_entries += 1
            # else:
            #     print(f"⏩ Skipping existing university: {processed.get('name')}, {processed.get('city')}, {processed.get('country')}")
            processed = process_institution(inst)
            save_to_db(processed)
            total += 1

        offset += LIMIT
        print(f"{country_name}: {total} universities loaded so far...")
        time.sleep(1)

# -----------------------
# Check if country already exists in database
# -----------------------
def country_exists(country_name):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM universities WHERE country = ? LIMIT 1", (country_name,))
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
        fetch_all_institutions(c["oid"], c["name"])
        time.sleep(2)
