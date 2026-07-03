import os
from flask import Flask, render_template, request
from src.database import Database

# Configure template and static folder relative to app.py
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
template_dir = os.path.join(base_dir, 'templates')
static_dir = os.path.join(base_dir, 'static')
db_path = os.path.join(base_dir, 'database', 'medical.db')

app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
db = Database(db_path)
db.setup() # Ensure DB is setup on app start

@app.route("/")
def dashboard():
    stats = db.get_dashboard_stats()
    return render_template("dashboard.html", stats=stats)

@app.route("/inspector")
def record_inspector():
    query = request.args.get("query", "")
    records = []
    if query:
        df = db.search_records(query)
        if not df.empty:
            records = df.to_dict('records')
    return render_template("inspector.html", records=records, query=query)

@app.route("/flagged")
def flagged_records():
    df = db.get_flagged_records()
    records = df.to_dict('records') if not df.empty else []
    return render_template("flagged.html", records=records)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
