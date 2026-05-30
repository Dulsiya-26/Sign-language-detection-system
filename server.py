import os
from flask import Flask, request, jsonify
from database import init_db, execute_query

app = Flask(__name__)

# Try initializing database when server starts
init_db()

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    query = "SELECT id, name FROM users WHERE email = %s AND password = %s"
    user = execute_query(query, (email, password), fetch_one=True)
    
    if user:
        return jsonify({"success": True, "user_id": user['id'], "name": user['name']})
    return jsonify({"success": False, "message": "Invalid credentials"}), 401

@app.route('/signup', methods=['POST'])
def signup():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    
    # Check if email exists
    query = "SELECT id FROM users WHERE email = %s"
    if execute_query(query, (email,), fetch_one=True):
        return jsonify({"success": False, "message": "Email already registered"}), 400
        
    insert_query = "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)"
    user_id = execute_query(insert_query, (name, email, password))
    
    if user_id:
        return jsonify({"success": True, "user_id": user_id})
    return jsonify({"success": False, "message": "Failed to register"}), 500

@app.route('/save', methods=['POST'])
def save_detection():
    data = request.json
    user_id = data.get('user_id')
    gesture_text = data.get('gesture_text')
    
    if not user_id or not gesture_text:
        return jsonify({"success": False, "message": "Missing arguments"}), 400
        
    query = "INSERT INTO detections (user_id, gesture_text) VALUES (%s, %s)"
    result = execute_query(query, (user_id, gesture_text))
    
    if result:
        return jsonify({"success": True})
    return jsonify({"success": False, "message": "Failed to save"}), 500

@app.route('/history', methods=['GET'])
def get_history():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"success": False, "message": "User ID required"}), 400
        
    query = "SELECT gesture_text, timestamp FROM detections WHERE user_id = %s ORDER BY timestamp DESC LIMIT 50"
    results = execute_query(query, (user_id,), fetch=True)
    
    return jsonify({"success": True, "data": results})


# For prediction, we need to import from our ML module
# We import here locally to avoid circular dependencies or early crash if model not loaded
@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        landmarks = data.get('landmarks')
        if not landmarks or len(landmarks) != 63:
            return jsonify({"success": False, "message": "Invalid or missing 63 landmarks"}), 400
        
        # Import predictor dynamically to prevent init issues
        from detection import predict_gesture
        prediction = predict_gesture(landmarks)
        
        return jsonify({"success": True, "gesture": prediction})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

def start_server():
    """Runs the Flask server - ideally run in a separate thread"""
    print("Starting Flask Server...")
    app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)

if __name__ == '__main__':
    start_server()
