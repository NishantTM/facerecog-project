# Import required libraries
import tkinter as tk                     # Tkinter for GUI (windows, buttons, labels)
from tkinter import messagebox           # Messagebox for pop-up alerts
import cv2                               # OpenCV for camera access and image handling
import mysql.connector                   # MySQL connector to interact with database
import pickle                            # Pickle for saving/loading Python objects (embeddings)
import numpy as np                       # NumPy for numerical arrays
import face_recognition                  # Face recognition library for encoding faces

# --- Database Manager Class ---
class DatabaseManager:
    def __init__(self):
        # Connect to MySQL database
        self.conn = mysql.connector.connect(
            host="localhost",            # Database host (local machine)
            user="root",                 # MySQL username
            password="Nishant123",       # MySQL password
            database="face_recog"        # Database name
        )
        self.cursor = self.conn.cursor() # Cursor object to execute SQL queries
        self._create_tables()            # Call function to create tables if not exist

    def _create_tables(self):
        # Create 'users' table to store user info and image
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) UNIQUE NOT NULL,
            image LONGBLOB
        )
        """)
        # Create 'embeddings' table to store face encodings linked to users
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS embeddings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT,
            embedding BLOB,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """)
        self.conn.commit()  # Save changes to database

    def save_user(self, name, frame, embedding):
        # Convert captured image frame to bytes for storage
        _, buffer = cv2.imencode('.jpg', frame)
        img_bytes = buffer.tobytes()

        try:
            # Insert new user with name + image
            self.cursor.execute("INSERT INTO users (name, image) VALUES (%s, %s)", (name, img_bytes))
            user_id = self.cursor.lastrowid  # Get ID of newly inserted user
        except mysql.connector.errors.IntegrityError:
            # If user already exists, fetch their ID
            self.cursor.execute("SELECT id FROM users WHERE name=%s", (name,))
            user_id = self.cursor.fetchone()[0]

        # Save face embedding (encoding) linked to user
        emb_blob = pickle.dumps(np.array(embedding, dtype=np.float32))
        self.cursor.execute("INSERT INTO embeddings (user_id, embedding) VALUES (%s, %s)", (user_id, emb_blob))
        self.conn.commit()  # Save changes

# --- Camera Preview Function ---
def open_camera_preview():
    cap = cv2.VideoCapture(0)  # Open webcam (0 = default camera)
    frame = None
    while True:
        ret, frame = cap.read()  # Capture frame from webcam
        if not ret:
            break
        # Show live preview window
        cv2.imshow("Camera Preview - Press SPACE to Capture / ESC to Cancel", frame)
        key = cv2.waitKey(1)     # Wait for key press
        if key == 32:            # SPACE key pressed → capture frame
            break
        elif key == 27:          # ESC key pressed → cancel
            frame = None
            break
    cap.release()                # Release camera
    cv2.destroyAllWindows()      # Close preview window
    return frame   
              # Return captured frame (or None if cancelled)
# --- Register User Function ---
def register_user():
    name = name_entry.get().strip()  # Get name from text entry box
    if not name:
        messagebox.showerror("Error", "Please enter a name")  # Show error if empty
        return

    frame = open_camera_preview()    # Open camera preview and capture frame
    if frame is None:
        messagebox.showinfo("Cancelled", "Capture cancelled") # If cancelled, show info
        return

    # Convert frame to RGB (face_recognition requires RGB format)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    encodings = face_recognition.face_encodings(rgb_frame)  # Get face encodings
    if not encodings:
        messagebox.showerror("Error", "No face detected. Please try again with better lighting or framing.")
        return

    # Save user info + image + encoding into database
    db.save_user(name, frame, encodings[0])
    messagebox.showinfo("Success", f"✅ User {name} registered successfully!")

# --- Initialize Database ---
db = DatabaseManager()

# --- Tkinter GUI Window ---
root = tk.Tk()
root.title("Face Registration System")   # Window title

# Title label
tk.Label(root, text="📸 Register New User", font=("Verdana", 16, "bold")).pack(pady=10)

# Name entry field
tk.Label(root, text="Enter your name:", font=("Arial", 12)).pack(pady=5)
name_entry = tk.Entry(root, width=30, font=("Arial", 12))
name_entry.pack(pady=5)

# Buttons
tk.Button(root, text="Capture & Register", command=register_user, bg="green", fg="white", font=("Arial", 12, "bold")).pack(pady=10)
tk.Button(root, text="Exit", command=root.quit, bg="red", fg="white", font=("Arial", 12, "bold")).pack(pady=5)

# Run the Tkinter event loop
root.mainloop()

# import tkinter as tk
# from tkinter import messagebox
# import cv2
# import mysql.connector
# import pickle
# import numpy as np
# import face_recognition

# # --- Database Manager ---
# class DatabaseManager:
#     def __init__(self):
#         self.conn = mysql.connector.connect(
#             host="localhost",
#             user="root",          # your MySQL user
#             password="Nishant123",   # your MySQL password
#             database="face_recog"
#         )
#         self.cursor = self.conn.cursor()
#         self._create_tables()

#     def _create_tables(self):
#         self.cursor.execute("""
#         CREATE TABLE IF NOT EXISTS users (
#             id INT AUTO_INCREMENT PRIMARY KEY,
#             name VARCHAR(255) UNIQUE NOT NULL,
#             image LONGBLOB
#         )
#         """)
#         self.cursor.execute("""
#         CREATE TABLE IF NOT EXISTS embeddings (
#             id INT AUTO_INCREMENT PRIMARY KEY,
#             user_id INT,
#             embedding BLOB,
#             FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
#         )
#         """)
#         self.conn.commit()

#     def save_user(self, name, frame, embedding):
#         # Convert image to bytes
#         _, buffer = cv2.imencode('.jpg', frame)
#         img_bytes = buffer.tobytes()

#         try:
#             self.cursor.execute("INSERT INTO users (name, image) VALUES (%s, %s)", (name, img_bytes))
#             user_id = self.cursor.lastrowid
#         except mysql.connector.errors.IntegrityError:
#             self.cursor.execute("SELECT id FROM users WHERE name=%s", (name,))
#             user_id = self.cursor.fetchone()[0]

#         emb_blob = pickle.dumps(np.array(embedding, dtype=np.float32))
#         self.cursor.execute("INSERT INTO embeddings (user_id, embedding) VALUES (%s, %s)", (user_id, emb_blob))
#         self.conn.commit()

# # --- GUI ---
# def open_camera_preview():
#     cap = cv2.VideoCapture(0)
#     frame = None
#     while True:
#         ret, frame = cap.read()
#         if not ret:
#             break
#         cv2.imshow("Camera Preview - Press SPACE to Capture / ESC to Cancel", frame)
#         key = cv2.waitKey(1)
#         if key == 32:  # SPACE key
#             break
#         elif key == 27:  # ESC key
#             frame = None
#             break
#     cap.release()
#     cv2.destroyAllWindows()
#     return frame

# def register_user():
#     name = name_entry.get().strip()
#     if not name:
#         messagebox.showerror("Error", "Please enter a name")
#         return

#     frame = open_camera_preview()
#     if frame is None:
#         messagebox.showinfo("Cancelled", "Capture cancelled")
#         return

#     rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#     encodings = face_recognition.face_encodings(rgb_frame)
#     if not encodings:
#         messagebox.showerror("Error", "No face detected. Please try again with better lighting or framing.")
#         return

#     db.save_user(name, frame, encodings[0])
#     messagebox.showinfo("Success", f"User {name} registered successfully!")

# # Initialize DB
# db = DatabaseManager()

# # Tkinter window
# root = tk.Tk()
# root.title("Face Registration")

# tk.Label(root, text="Enter your name:").pack(pady=5)
# name_entry = tk.Entry(root, width=30)
# name_entry.pack(pady=5)

# tk.Button(root, text="Capture & Register", command=register_user).pack(pady=10)

# root.mainloop()
