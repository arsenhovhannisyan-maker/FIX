from fastapi import FastAPI
from app.fix_session import start_fix, get_latest_fix_date
import threading

app = FastAPI()

threading.Thread(target=start_fix, daemon=True).start()

@app.get("/get-fix-data")
def get_fix_data():
    date = get_latest_fix_date()
    if date:
        return {"date": date}
    return {"date": None, "message": "No FIX messages received yet"}
