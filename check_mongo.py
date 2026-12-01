"""Quick MongoDB connection check.  Run from the project folder:   python check_mongo.py"""
import sys

from backend.app.core.config import MONGODB_DB_NAME, MONGODB_URI
from backend.app.db.mongo import get_db, ping


def hide_password(uri: str) -> str:
    if "@" in uri and "://" in uri:
        scheme, rest = uri.split("://", 1)
        return f"{scheme}://***:***@{rest.split('@', 1)[1]}"
    return uri


print("Connecting to:", hide_password(MONGODB_URI))
if not ping():
    print("FAILED - MongoDB is not reachable. Is the MongoDB service running? Is MONGODB_URI correct in .env?")
    sys.exit(1)

db = get_db()
print(f"OK - connected. Database '{MONGODB_DB_NAME}' collections:", db.list_collection_names() or "(none yet)")
