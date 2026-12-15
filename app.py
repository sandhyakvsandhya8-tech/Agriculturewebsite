from flask import Flask, request, session, redirect, url_for
from flask_cors import CORS
import tensorflow as tf
import numpy as np
from tensorflow.keras.preprocessing import image
import os
from models import db, Image, Prediction, SensorReading

app = Flask(__name__)
CORS(app)
app.secret_key = "plant-twin-secret-123"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///farm.db'
db.init_app(app)
with app.app_context():
    db.create_all()

# Load model
model = tf.keras.models.load_model("model.keras")
with open("class_names.txt") as f:
    class_names = [line.strip() for line in f]

# ===== COMMON DESIGN =====
def header(active=""):
    def link(url, name):
        cls = "background:#166534;color:white" if active == name else "background:white;color:#333"
        return f'<a href="{url}" style="text-decoration:none;border:1px solid #ddd;padding:8px 16px;border-radius:30px;font-size:14px;{cls}">{name}</a>'
    return f"""
    <div style="background:white;padding:20px 40px;display:flex;align-items:center;gap:10px;flex-wrap:wrap">
      <span style="font-size:40px">🌱</span>
      <h1 style="color:#14532d;font-size:32px;margin:0">Plant Twin - Digital Twin</h1>
      <div style="display:flex;gap:10px;margin-left:20px;flex-wrap:wrap">
        {link('/', '📷 Upload')}
        {link('/dashboard', '📊 Twin Dashboard')}
        {link('/timeline', '📈 Timeline')}
        {link('/alerts', '⚠️ Alerts')}
        {link('/login', '👤 Login')}
      </div>
    </div>
    """

def page(title, body, active=""):
    return f"""
    <html><head><title>{title}</title></head>
    <body style="font-family:Arial;margin:0;background:#f4f8f4">
    {header(active)}
    <div style="max-width:800px;margin:30px auto;padding:30px;background:white;border-radius:15px;text-align:center;box-shadow:0 2px 10px #ddd">
    {body}
    </div>
    </body></html>
    """

# ===== 1. UPLOAD =====
@app.route("/")
def home():
    return page("Upload", """
    <h2>Upload Leaf Photo</h2>
    <p>Upload a leaf photo to check disease</p>
    <form action="/predict" method="post" enctype="multipart/form-data">
      <input type="file" name="file" required><br><br>
      <button style="background:#166534;color:white;border:none;padding:14px 30px;border-radius:10px;font-size:18px;cursor:pointer" type="submit">Analyze 🔍</button>
    </form>
    """, "📷 Upload")

# ===== 2. PREDICT =====
@app.route("/predict", methods=["POST"])
def predict():
    file = request.files["file"]
    filepath = "temp.jpg"
    file.save(filepath)
    img = image.load_img(filepath, target_size=(224, 224))
    img_array = image.img_to_array(img) / 255.0
    img_array = np.expand_dims(img_array, axis=0)
    pred = model.predict(img_array)
    result = class_names[np.argmax(pred)]
    confidence = float(np.max(pred) * 100)
    new_pred = Prediction(disease=result, confidence=confidence)
    db.session.add(new_pred)
    db.session.commit()
    os.remove(filepath)
    return page("Result", f"""
    <h2>Result</h2>
    <p style="font-size:24px;color:#14532d;font-weight:bold">{result}</p>
    <p>Confidence: {confidence:.1f}%</p>
    <a href="/">← Upload Another</a> | <a href="/dashboard">Go to Dashboard →</a>
    """, "📷 Upload")

@app.route("/api/predict", methods=["POST"])
def api_predict():
    file = request.files["file"]
    filepath = "temp.jpg"
    file.save(filepath)
    img = image.load_img(filepath, target_size=(224, 224))
    img_array = image.img_to_array(img) / 255.0
    img_array = np.expand_dims(img_array, axis=0)
    pred = model.predict(img_array)
    result = class_names[np.argmax(pred)]
    confidence = float(np.max(pred) * 100)
    new_pred = Prediction(disease=result, confidence=confidence)
    db.session.add(new_pred)
    db.session.commit()
    os.remove(filepath)
    return {"disease": result, "confidence": confidence}

# ===== 3. TWIN API =====
@app.route("/twin/<int:plant_id>")
def twin(plant_id):
    last = Prediction.query.order_by(Prediction.id.desc()).first()
    return {
        "plant_id": plant_id,
        "last_disease": last.disease if last else "No data",
        "last_confidence": last.confidence if last else 0,
        "temp": 28.5,
        "humidity": 85,
        "soil_moisture": 60
    }

# ===== 4. SENSOR API =====
@app.route("/sensor", methods=["POST"])
def sensor():
    data = request.get_json()
    new_reading = SensorReading(
        plot_id=1,
        temp=data.get("temp"),
        humidity=data.get("humidity"),
        soil_moisture=data.get("soil_moisture")
    )
    db.session.add(new_reading)
    db.session.commit()
    return {"saved": True, "message": "Sensor data saved"}

# ===== 5. DASHBOARD PAGE =====
@app.route("/dashboard")
def dashboard():
    last = Prediction.query.order_by(Prediction.id.desc()).first()
    total = Prediction.query.count()
    last_sensor = SensorReading.query.order_by(SensorReading.id.desc()).first()
    last_disease = last.disease if last else "No data"
    last_conf = round(last.confidence, 1) if last else 0
    temp = last_sensor.temp if last_sensor else 28.5
    humidity = last_sensor.humidity if last_sensor else 85
    moisture = last_sensor.soil_moisture if last_sensor else 60
    username = session.get("username", "Guest")
    return page("Dashboard", f"""
    <h2>📊 Twin Dashboard</h2>
    <p>Welcome <b>{username}</b> | <a href="/logout">Logout</a></p>
    <div style="display:flex;gap:15px;justify-content:center;flex-wrap:wrap">
      <div style="background:#f0fdf4;padding:20px;border-radius:10px;flex:1">🌿 Last Disease<br><b>{last_disease}</b></div>
      <div style="background:#eff6ff;padding:20px;border-radius:10px;flex:1">🎯 Confidence<br><b>{last_conf}%</b></div>
      <div style="background:#fef3c7;padding:20px;border-radius:10px;flex:1">📸 Total Scans<br><b>{total}</b></div>
    </div><br>
    <div style="display:flex;gap:15px;justify-content:center;flex-wrap:wrap">
      <div style="background:#f0fdf4;padding:20px;border-radius:10px;flex:1">🌡️ Temp<br><b>{temp}°C</b></div>
      <div style="background:#eff6ff;padding:20px;border-radius:10px;flex:1">💧 Humidity<br><b>{humidity}%</b></div>
      <div style="background:#fef3c7;padding:20px;border-radius:10px;flex:1">🌱 Soil Moisture<br><b>{moisture}%</b></div>
    </div>
    <p>Plant Status: Healthy ✅</p>
    """, "📊 Twin Dashboard")

# ===== 6. TIMELINE PAGE =====
@app.route("/timeline")
def timeline():
    preds = Prediction.query.order_by(Prediction.id.desc()).limit(20).all()
    rows = ""
    for p in preds:
        rows += f"<p>📸 Prediction {p.id} - {p.disease} ({p.confidence:.1f}%)</p>"
    if not rows:
        rows = "<p>No predictions yet. Upload a leaf first.</p>"
    return page("Timeline", f"""
    <h2>📈 Growth Timeline</h2>
    <div style="text-align:left">
      {rows}
      <p>🌱 Day 1 - Seed Planted</p>
      <p>🌿 Day 15 - First Leaves</p>
      <p>🍃 Day 30 - Healthy Growth</p>
    </div>
    """, "📈 Timeline")

# ===== 7. ALERTS PAGE =====
@app.route("/alerts")
def alerts_page():
    risky = Prediction.query.filter(Prediction.confidence > 80).order_by(Prediction.id.desc()).all()
    rows = ""
    for a in risky:
        rows += f"<p>⚠️ {a.disease} - Confidence {a.confidence:.1f}%</p>"
    if not rows:
        rows = "<p>✅ No high-risk alerts. Your plant is safe.</p><p>💧 Low moisture - Water needed</p>"
    return page("Alerts", f"""
    <h2>⚠️ Alerts</h2>
    <div style="background:#fff3cd;padding:20px;border-radius:10px;text-align:left">
      {rows}
    </div>
    """, "⚠️ Alerts")

@app.route("/api/alerts")
def api_alerts():
    risky = Prediction.query.filter(Prediction.confidence > 80).all()
    return {"alerts": [{"id": p.id, "disease": p.disease, "confidence": p.confidence} for p in risky]}

# ===== 8. LOGIN =====
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        session["username"] = request.form.get("username")
        return redirect(url_for("dashboard"))
    return page("Login", """
    <h2>👤 Login</h2>
    <form method="post">
      <input type="text" name="username" placeholder="Username" required style="padding:12px;width:80%;margin:5px;border-radius:8px;border:1px solid #ddd"><br>
      <input type="password" name="password" placeholder="Password" required style="padding:12px;width:80%;margin:5px;border-radius:8px;border:1px solid #ddd"><br><br>
      <button style="background:#166534;color:white;border:none;padding:12px 30px;border-radius:10px;font-size:16px;cursor:pointer" type="submit">Login</button>
    </form>
    <p>Demo: Any username/password works</p>
    """, "👤 Login")

@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)