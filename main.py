import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk
import cv2
import mediapipe as mp
import threading
import pyttsx3
import requests
import json
import csv
import io
import server

# Removed global pyttsx3.init() to avoid COM threading issues

class SignLanguageApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sign Language Detection System")
        self.root.geometry("900x650")
        
        # User state
        self.current_user_id = None
        self.current_user_name = None
        
        # Detection states
        self.is_detecting = False
        self.current_detected_text = ""
        self.sentence_buffer = ""
        self.api_predict_pending = False
        
        # Webcam & MediaPipe setup
        self.cap = None
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.5)
        
        # Start Backend Server in Background
        self.api_thread = threading.Thread(target=server.start_server, daemon=True)
        self.api_thread.start()
        
        self.show_login_screen()
        
    def show_login_screen(self):
        self.clear_window()
        
        frame = tk.Frame(self.root, padx=50, pady=50)
        frame.pack(expand=True)
        
        tk.Label(frame, text="Sign Language System", font=("Helvetica", 24, "bold")).pack(pady=20)
        
        tk.Label(frame, text="Email:").pack()
        self.email_entry = tk.Entry(frame, width=30)
        self.email_entry.insert(0, "test@test.com")
        self.email_entry.pack(pady=5)
        
        tk.Label(frame, text="Password:").pack()
        self.password_entry = tk.Entry(frame, width=30, show="*")
        self.password_entry.insert(0, "password")
        self.password_entry.pack(pady=5)
        
        btn_frame = tk.Frame(frame)
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Login", width=10, command=self.do_login).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Sign Up", width=10, command=self.do_signup).pack(side=tk.LEFT, padx=5)
        
    def do_login(self):
        email = self.email_entry.get()
        pwd = self.password_entry.get()
        try:
            res = requests.post("http://127.0.0.1:5000/login", json={"email": email, "password": pwd}).json()
            if res.get("success"):
                self.current_user_id = res['user_id']
                self.current_user_name = res['name']
                self.show_main_screen()
            else:
                messagebox.showerror("Error", res.get("message"))
        except:
            messagebox.showerror("Error", "Backend server not responding. Ensure MySQL is running.")
            
    def do_signup(self):
        email = self.email_entry.get()
        pwd = self.password_entry.get()
        try:
            res = requests.post("http://127.0.0.1:5000/signup", json={"name": "New User", "email": email, "password": pwd}).json()
            if res.get("success"):
                messagebox.showinfo("Success", "Registered! You can now login.")
            else:
                messagebox.showerror("Error", res.get("message"))
        except:
            messagebox.showerror("Error", "Backend server not responding.")

    def show_main_screen(self):
        self.clear_window()
        
        # Left Panel (Webcam & Controls)
        left_frame = tk.Frame(self.root, bg="#2c3e50")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.video_label = tk.Label(left_frame)
        self.video_label.pack(pady=10)
        
        self.hud_label = tk.Label(left_frame, text="Detected: None", font=("Helvetica", 18), fg="white", bg="#2c3e50")
        self.hud_label.pack()
        
        btn_frame = tk.Frame(left_frame, bg="#2c3e50")
        btn_frame.pack(pady=10)
        
        self.btn_toggle = tk.Button(btn_frame, text="Start Camera", command=self.toggle_camera, width=15)
        self.btn_toggle.grid(row=0, column=0, padx=5, pady=5)
        
        tk.Button(btn_frame, text="Add to Sentence", command=self.add_to_sentence, width=15).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(btn_frame, text="Save & Speak", command=self.save_and_speak, width=15).grid(row=1, column=0, padx=5, pady=5)
        tk.Button(btn_frame, text="Clear", command=self.clear_text, width=15).grid(row=1, column=1, padx=5, pady=5)
        
        self.sentence_label = tk.Label(left_frame, text="Sentence: ", font=("Helvetica", 14), fg="yellow", bg="#2c3e50")
        self.sentence_label.pack(pady=10)
        
        # Right Panel (History Menu)
        right_frame = tk.Frame(self.root, width=300, bg="#ecf0f1", padx=10, pady=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        tk.Label(right_frame, text=f"Welcome, {self.current_user_name}", font=("Helvetica", 14, "bold"), bg="#ecf0f1").pack(pady=10)
        
        tk.Button(right_frame, text="Refresh History", command=self.load_history).pack(fill=tk.X, pady=5)
        tk.Button(right_frame, text="Export CSV", command=self.export_csv).pack(fill=tk.X, pady=5)
        tk.Button(right_frame, text="Logout", command=self.logout).pack(fill=tk.X, pady=5)
        
        self.history_tree = ttk.Treeview(right_frame, columns=("Gesture", "Time"), show="headings", height=20)
        self.history_tree.heading("Gesture", text="Gesture/Sentence")
        self.history_tree.heading("Time", text="Timestamp")
        self.history_tree.column("Gesture", width=130)
        self.history_tree.column("Time", width=120)
        self.history_tree.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.load_history()

    def toggle_camera(self):
        if self.is_detecting:
            self.is_detecting = False
            self.btn_toggle.config(text="Start Camera")
            if self.cap:
                self.cap.release()
            self.video_label.config(image='')
        else:
            self.is_detecting = True
            self.btn_toggle.config(text="Stop Camera")
            self.cap = cv2.VideoCapture(0)
            self.update_frame()
            
    def update_frame(self):
        if not self.is_detecting or not self.cap.isOpened():
            return
            
        ret, frame = self.cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.hands.process(frame_rgb)
            
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    self.mp_drawing.draw_landmarks(frame_rgb, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                    
                    # Extract 63 landmarks (x,y,z * 21)
                    parsed_landmarks = []
                    for lm in hand_landmarks.landmark:
                        parsed_landmarks.extend([lm.x, lm.y, lm.z])
                    
                    # Call local model or API asynchronously (using a simple thread to avoid lag)
                    if not getattr(self, "api_predict_pending", False):
                        self.api_predict_pending = True
                        threading.Thread(target=self.api_predict, args=(parsed_landmarks,)).start()
            
            img = Image.fromarray(frame_rgb)
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)
            
        self.root.after(30, self.update_frame) # loop ~30 FPS

    def api_predict(self, landmarks):
        try:
            res = requests.post("http://127.0.0.1:5000/predict", json={"landmarks": landmarks}, timeout=1).json()
            if res.get("success"):
                self.current_detected_text = res.get("gesture")
                self.root.after(0, lambda text=self.current_detected_text: self.hud_label.config(text=f"Detected: {text}"))
        except:
            pass # ignore timeouts for fluid video
        finally:
            self.api_predict_pending = False

    def add_to_sentence(self):
        if self.current_detected_text and self.current_detected_text != "?":
            self.sentence_buffer += self.current_detected_text
            self.sentence_label.config(text=f"Sentence: {self.sentence_buffer}")

    def clear_text(self):
        self.sentence_buffer = ""
        self.current_detected_text = ""
        self.sentence_label.config(text="Sentence: ")
        self.hud_label.config(text="Detected: None")

    def save_and_speak(self):
        text = self.sentence_buffer if self.sentence_buffer else self.current_detected_text
        if not text or text == "?":
            return
            
        # Avoid threading PyTTSx3 to prevent SAPI5 COM object runtime errors
        self.speak(text)
        
        # Save to DB API
        try:
            requests.post("http://127.0.0.1:5000/save", json={
                "user_id": self.current_user_id,
                "gesture_text": text
            })
            self.load_history()
        except:
            pass

    def speak(self, text):
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()

    def load_history(self):
        try:
            res = requests.get(f"http://127.0.0.1:5000/history?user_id={self.current_user_id}").json()
            if res.get("success"):
                for item in self.history_tree.get_children():
                    self.history_tree.delete(item)
                for row in res.get("data"):
                    # Format timestamp cleanly
                    ts = row['timestamp']
                    self.history_tree.insert("", "end", values=(row['gesture_text'], ts))
        except:
            pass

    def export_csv(self):
        try:
            res = requests.get(f"http://127.0.0.1:5000/history?user_id={self.current_user_id}").json()
            if res.get("success"):
                with open("history_export.csv", "w", newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(["Gesture", "Timestamp"])
                    for row in res["data"]:
                        writer.writerow([row["gesture_text"], row["timestamp"]])
                messagebox.showinfo("Exported", "Saved to history_export.csv")
        except:
            messagebox.showerror("Error", "Could not export.")

    def logout(self):
        if self.cap:
            self.cap.release()
        self.is_detecting = False
        self.current_user_id = None
        self.show_login_screen()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = SignLanguageApp(root)
    root.protocol("WM_DELETE_WINDOW", root.quit)
    root.mainloop()
