import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import GlobalAveragePooling2D, Dense, Dropout
from tensorflow.keras.models import Model

IMG_SIZE = 224
BATCH_SIZE = 32
EPOCHS = 5

train_datagen = ImageDataGenerator(rescale=1./255, validation_split=0.2)

train_data = train_datagen.flow_from_directory("PlantVillage",target_size=(IMG_SIZE,IMG_SIZE),batch_size=BATCH_SIZE, class_mode="categorical",subset='training') 
val_data = train_datagen.flow_from_directory("PlantVillage",target_size=(IMG_SIZE,IMG_SIZE),batch_size=BATCH_SIZE, class_mode="categorical",subset='validation')
base = MobileNetV2(weights="imagenet", include_top=False, input_shape=(IMG_SIZE, IMG_SIZE, 3))
base.trainable = False

x = base.output
x = GlobalAveragePooling2D()(x)
x = Dense(units=128, activation="relu")(x)
x = Dropout(rate=0.3)(x)
output = Dense(units=len(train_data.class_indices), activation="softmax")(x)

model = Model(inputs=base.input, outputs=output)
model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])
model.fit(train_data, validation_data=val_data, epochs=EPOCHS)

model.save("model.keras")
print("Saved model.keras")

with open("class_names.txt", "w") as f:
    for name in train_data.class_indices:
        f.write(name + "\n")
print("Saved class_names.txt")