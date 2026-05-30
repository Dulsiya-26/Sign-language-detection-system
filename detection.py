import os
import json
        

def predict_gesture(landmarks_list):
    """
    Predicts gesture given a 63-element list of landmarks (x, y, z for 21 points).
    Instead of using the dummy NN, we use absolute mathematical coordinate mapping 
    for extreme accuracy on the 6 requested words.
    """
    # Helper to get the Y coordinate (0.0 is top of screen, 1.0 is bottom)
    def y(i): return landmarks_list[i*3 + 1]
    
    # Check which fingers are extended (Tip is higher than the PIP joint)
    index_up  = y(8) < y(6)
    middle_up = y(12) < y(10)
    ring_up   = y(16) < y(14)
    pinky_up  = y(20) < y(18)
    
    fingers_curled = not index_up and not middle_up and not ring_up and not pinky_up
    
    # 1. "Good" (Thumbs Up) -> Fingers curled, thumb tip is pointing up (higher than its base)
    if fingers_curled and y(4) < y(3) and y(4) < y(5):
        return "Good"
        
    # 2. "Bad" (Thumbs Down) -> Fingers curled, thumb tip is pointing down
    if fingers_curled and y(4) > y(3) and y(4) > y(5):
        return "Bad"
        
    # 3. "Fist" -> All fingers curled, thumb is neutral/tucked
    if fingers_curled:
        return "Fist"
        
    # 4. "Pointing Above" -> ONLY index finger is up
    if index_up and not middle_up and not ring_up and not pinky_up:
        return "Pointing Above"
        
    # 5. "Peace" -> Index and Middle are up
    if index_up and middle_up and not ring_up and not pinky_up:
        return "Peace"
        
    # 6. "Hello / Stop" -> All four main fingers extended upwards
    if index_up and middle_up and ring_up and pinky_up:
        return "Hello"
        
    # Fallback to empty if it matches no distinct mapped gesture
    return "?"

# We don't initialize MediaPipe here. MediaPipe will be initialized in main.py 
# (the Tkinter front-end) to draw on the screen and process live frames. 
# main.py will then extract landmarks and either call this function directly 
# or send them via the local Flask API.
