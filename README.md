# Sign Language Recognition and Detection System

A complete real-time Sign Language Recognition desktop application built with Python. 
It uses OpenCV and MediaPipe for hand tracking, a neural network (TensorFlow/Keras) for gesture classification, a Tkinter UI, and a Flask API backed by a MySQL database for storing users and gesture history.

## Features
- **Real-Time Detection**: Captures webcam frames to detect hand landmarks via MediaPipe.
- **Gesture Classification**: Uses a simple Neural Network to predict sign language gestures (e.g., A-Z).
- **History & DB**: Saves detections per user in a local MySQL database.
- **APIs**: Exposes `/predict`, `/save`, `/history`, and `/login` via a locally running Flask server.
- **Voice Feedback (TTS)**: Translates formed sentences or gestures into audio using `pyttsx3`.
- **Export**: Export your detection history easily to CSV.

## Architecture
- **Frontend**: A Tkinter window displaying an OpenCV webcam feed.
- **Backend**: A local Flask server thread handling REST calls to keep database operations separate from UI looping.
- **Database**: MySQL.

## Setup Instructions

### 1. Prerequisites
- Python 3.9+ installed.
- MySQL Server installed and running locally.

### 2. Database Configuration
By default, the application connects to MySQL with:
- **Host**: `localhost`
- **User**: `root`
- **Password**: `"root"`

If your MySQL setup differs, edit `database.py` and modify `DB_CONFIG`. The tables will be created automatically on first run.

### 3. Install Requirements
Create a virtual environment (optional but recommended):
```bash
python -m venv venv
venv\Scripts\activate
```

Install the dependencies:
```bash
pip install -r requirements.txt
```

### 4. Running the Application
To start the entire system (both the Flask backend and the Tkinter UI):
```bash
python main.py
```
> Wait a few seconds for the model to load and the webcam to turn on! You can now register a user, log in, and begin detecting.

---

## Machine Learning & Model Training

This repository includes a *mock/empty model* generator for immediate out-of-the-box testing without waiting for a massive dataset to download.

### Training Your Own True Model:
1. Gather a dataset of MediaPipe 3D Landmarks (A-Z) or images.
2. If using landmarks, you need CSV files representing the 63 hand coordinate values + its label.
3. Edit the `train_model.py` script provided in this folder, adjust paths to your dataset, and run it:
   ```bash
   python train_model.py
   ```
4. This will overwrite `model/gesture_model.h5` and `model/labels.json`. When you restart the app, it will begin using your trained model instead of random guesses.
