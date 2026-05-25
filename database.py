import sqlite3

db = sqlite3.connect(
    "sentinel.db"
)

cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS whitelist (
    user_id TEXT,
    module TEXT,
    duration TEXT,
    reason TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS quarantines (
    user_id TEXT,
    reason TEXT
)
""")

db.commit()