from app.database import db
from app.ingest.seeder import seed_database
import logging

logging.basicConfig(level=logging.INFO)

db.execute("DELETE FROM measurements;")
db.execute("DELETE FROM profiles;")
db.execute("DELETE FROM trajectories;")
db.execute("DELETE FROM floats;")

seed_database()

print("Clean seed complete. Floats count:", db.query("SELECT count(*) as cnt FROM floats")[0]["cnt"])
