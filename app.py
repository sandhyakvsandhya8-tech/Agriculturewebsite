from flask import Flask, render_template, request
from flask_cors import CORS
import tensorflow as tf
import numpy as np
from tensorflow.keras.preprocessing import image
import os
from models import db,Image,Prediction,SensorReading
app = Flask(__name__)
CORS(app)
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///farm.db'
db.init_app(app)
with app.app_context():
    db.create_all()
# Load model
model = tf.keras.models.load_model("model.keras")
with open("class_names.txt") as f:
    class_names = [line.strip() for line in f]

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    file = request.files["file"]
    filepath = "temp.jpg"
    file.save(filepath)
    img = image.load_img(filepath, target_size=(224,224))
    img_array = image.img_to_array(img) / 255.0
    img_array = np.expand_dims(img_array, axis=0)
    pred = model.predict(img_array)
    result = class_names[np.argmax(pred)]
    confidence = float(np.max(pred) * 100)
    new_pred = Prediction(disease=result, confidence=confidence)
    db.session.add(new_pred)
    db.session.commit()
    os.remove(filepath)
    return render_template("index.html", result=result)
# STEP 5 - API Routes (Option A - Flask)
classmethod
@app.route("/api/predict", methods=["POST"])
def api_predict():
    file = request.files["file"]
    filepath = "temp.jpg"
    file.save(filepath)
    img = image.load_img(filepath, target_size=(224,224))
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

@app.route("/alerts")
def alerts():
    risky = Prediction.query.filter(Prediction.confidence > 80).all()
    return {"alerts": [{"id": p.id, "disease": p.disease, "confidence": p.confidence} for p in risky]}
if __name__ == "__main__":
    app.run(debug=True)