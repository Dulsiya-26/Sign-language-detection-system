import os
import json
import numpy as np

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping

MODEL_DIR = 'model'
MODEL_PATH = os.path.join(MODEL_DIR, 'gesture_model.h5')
LABELS_PATH = os.path.join(MODEL_DIR, 'labels.json')

def create_synthetic_data(num_samples=1000, num_classes=26):
    """
    Creates dummy data representing MediaPipe landmarks.
    In a real scenario, you'd load from a CSV file where each row is 
    63 landmark coordinates + 1 label.
    """
    print("Generating synthetic data for model initialization...")
    # 63 features (21 landmarks * 3 coordinates (x,y,z))
    X = np.random.rand(num_samples, 63)
    # Random labels A-Z
    y = np.random.randint(0, num_classes, num_samples)
    return X, y

def build_model(input_shape=(63,), num_classes=26):
    """
    Constructs a Simple FeedForward Neural Network.
    """
    model = Sequential([
        Dense(128, activation='relu', input_shape=input_shape),
        Dropout(0.2),
        Dense(64, activation='relu'),
        Dropout(0.2),
        Dense(32, activation='relu'),
        # Output layer matching the number of alphabet classes
        Dense(num_classes, activation='softmax')
    ])
    
    model.compile(optimizer='adam',
                  loss='sparse_categorical_crossentropy',
                  metrics=['accuracy'])
    return model

def train():
    if not os.path.exists(MODEL_DIR):
        os.makedirs(MODEL_DIR)

    num_classes = 26
    # 1. Load Data (Replace with your actual dataset loading using Pandas)
    X_train, y_train = create_synthetic_data(num_samples=2000, num_classes=num_classes)
    
    # 2. Build Model
    model = build_model(input_shape=(63,), num_classes=num_classes)
    
    # 3. Train
    print("Training model...")
    early_stop = EarlyStopping(monitor='loss', patience=5, restore_best_weights=True)
    model.fit(X_train, y_train, epochs=20, batch_size=32, callbacks=[early_stop])
    
    # 4. Save
    model.save(MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")
    
    # Save Labels mapping
    labels_dict = {i: chr(65 + i) for i in range(num_classes)}
    with open(LABELS_PATH, 'w') as f:
        json.dump(labels_dict, f)
    print(f"Labels saved to {LABELS_PATH}")
    print("Training Complete! The system will now use this trained model.")

if __name__ == '__main__':
    train()
