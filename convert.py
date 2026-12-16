import keras
model = keras.models.load_model("model.h5")
model.save("model.keras")
print("saved ok")