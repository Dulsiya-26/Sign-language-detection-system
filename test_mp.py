import mediapipe as mp
try:
    print("Mediapipe version:", mp.__version__)
    print("Solutions available:", hasattr(mp, 'solutions'))
    if hasattr(mp, 'solutions'):
        print("Hands solution:", hasattr(mp.solutions, 'hands'))
except Exception as e:
    print("Error:", e)
