import tkinter as tk
from tkinter import messagebox, ttk
import cv2
import face_recognition
import numpy as np
import pickle
import mysql.connector
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)

# --- Database Manager ---
class DatabaseManager:
    def __init__(self):
        self.conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Nishant123",
            database="face_recog"
        )
        self.cursor = self.conn.cursor()

    def load_embeddings(self):
        self.cursor.execute("""
            SELECT users.name, embeddings.embedding
            FROM users JOIN embeddings ON users.id = embeddings.user_id
        """)
        rows = self.cursor.fetchall()
        names, embeddings = [], []
        for name, emb_blob in rows:
            names.append(name)
            embeddings.append(pickle.loads(emb_blob))
        return names, embeddings

    def mark_attendance(self, name):
        #MArk attrndece for the verified user
        self.cursor.execute("SELECT id FROM users WHERE name=%s", (name,))
        user_id = self.cursor.fetchone()[0]
        self.cursor.execute("INSERT INTO attendance (user_id) VALUES (%s)", (user_id,))
        self.conn.commit()
        logging.info(f"Attendance marked for {name}")

# --- GUI Functions ---
def verify_user():
    # Capture one frame from webcam
    cap = cv2.VideoCapture(0)
    ret, frame = cap.read()
    cap.release()

    if not ret:
        messagebox.showerror("Error", "Failed to capture image")
        return

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    encodings = face_recognition.face_encodings(rgb_frame)
    if not encodings:
        messagebox.showerror("Error", "No face detected")
        return

#Take first face encoding
    input_encoding = encodings[0]
    names, known_encodings = db.load_embeddings()

    matches = face_recognition.compare_faces(known_encodings, input_encoding)
    face_distances = face_recognition.face_distance(known_encodings, input_encoding)

    best_match_index = np.argmin(face_distances)
    if matches[best_match_index]:
        name = names[best_match_index]
        db.mark_attendance(name)
        messagebox.showinfo("Verified", f"✅ Welcome back, {name}! Attendance marked.")
    else:
        messagebox.showwarning("Unrecognized", "❌ Face not recognized. Try again or register first.")

#Create new window to display attendence
def show_attendance():
    viewer = tk.Toplevel(root)
    viewer.title("Today's Attendance")
    viewer.geometry("400x300")
    viewer.configure(bg="#f0f0f0")

    tk.Label(viewer, text="Attendance Records", font=("Arial", 14, "bold"), bg="#f0f0f0").pack(pady=10)

  #Treeview table for records
    tree = ttk.Treeview(viewer, columns=("Name", "Time"), show="headings", height=10)
    tree.heading("Name", text="Name")
    tree.heading("Time", text="Timestamp")
    tree.column("Name", width=150, anchor="center")
    tree.column("Time", width=150, anchor="center")
    tree.pack(fill="both", expand=True, padx=10, pady=10)

    today = datetime.now().date()
    db.cursor.execute("""
        SELECT users.name, attendance.timestamp
        FROM attendance
        JOIN users ON attendance.user_id = users.id
        WHERE DATE(attendance.timestamp) = %s
        ORDER BY attendance.timestamp DESC
    """, (today,))
    rows = db.cursor.fetchall()

    for name, timestamp in rows:
        tree.insert("", "end", values=(name, timestamp.strftime("%H:%M:%S")))


# --- Initialize DB ---
db = DatabaseManager()

# --- Main Window ---
root = tk.Tk()
root.title("Face Recognition Attendance System")
root.geometry("400x250")
root.configure(bg="#e6f2ff")

# Title
tk.Label(root, text="📸 Face Verification System", font=("Verdana", 18, "bold"), fg="darkblue", bg="#e6f2ff").pack(pady=15)

# Buttons
btn_style = {"font": ("Arial", 12, "bold"), "width": 25, "height": 2}


tk.Button(root, text="Start Verification", command=verify_user, bg="green", fg="white", **btn_style).pack(pady=10)
tk.Button(root, text="View Today's Attendance", command=show_attendance, bg="orange", fg="black", **btn_style).pack(pady=5)
tk.Button(root, text="Exit", command=root.quit, bg="red", fg="white", **btn_style).pack(pady=10)



root.mainloop()


# import tkinter as tk
# from tkinter import messagebox,ttk
# import cv2
# import face_recognition
# import numpy as np
# import pickle
# import mysql.connector
# import logging
# from datetime import datetime

# logging.basicConfig(level=logging.INFO)

# # --- Database Manager ---
# class DatabaseManager:
#     def __init__(self):
#         self.conn = mysql.connector.connect(
#             host="localhost",
#             user="root",
#             password="Nishant123",
#             database="face_recog"
#         )
#         self.cursor = self.conn.cursor()

#     def load_embeddings(self):
#         self.cursor.execute("""
#             SELECT users.name, embeddings.embedding
#             FROM users JOIN embeddings ON users.id = embeddings.user_id
#         """)
#         rows = self.cursor.fetchall()
#         names, embeddings = [], []
#         for name, emb_blob in rows:
#             names.append(name)
#             embeddings.append(pickle.loads(emb_blob))
#         return names, embeddings

#     def mark_attendance(self, name):
#         self.cursor.execute("SELECT id FROM users WHERE name=%s", (name,))
#         user_id = self.cursor.fetchone()[0]
#         self.cursor.execute("INSERT INTO attendance (user_id) VALUES (%s)", (user_id,))
#         self.conn.commit()
#         logging.info(f"Attendance marked for {name}")

# # --- GUI ---
# def verify_user():
#     cap = cv2.VideoCapture(0)
#     ret, frame = cap.read()
#     cap.release()

#     if not ret:
#         messagebox.showerror("Error", "Failed to capture image")
#         return

#Camera for verification
# def open_camera_for_verification():
#     cap = cv2.VideoCapture(0)
#     frame = None
#     while True:
#         ret, frame = cap.read()
#         if not ret:
#             break
#         cv2.imshow("Verification - Press SPACE to Capture / ESC to Cancel", frame)
#         key = cv2.waitKey(1)
#         if key == 32:  # SPACE
#             break
#         elif key == 27:  # ESC
#             frame = None
#             break
#     cap.release()
#     cv2.destroyAllWindows()
#     return frame

#     rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#     encodings = face_recognition.face_encodings(rgb_frame)
#     if not encodings:
#         messagebox.showerror("Error", "No face detected")
#         return

#     input_encoding = encodings[0]
#     names, known_encodings = db.load_embeddings()

#     matches = face_recognition.compare_faces(known_encodings, input_encoding)
#     face_distances = face_recognition.face_distance(known_encodings, input_encoding)

#     best_match_index = np.argmin(face_distances)
#     if matches[best_match_index]:
#         name = names[best_match_index]
#         db.mark_attendance(name)
#         messagebox.showinfo("Verified", f"Welcome back, {name}! Attendance marked.")
#     else:
#         messagebox.showwarning("Unrecognized", "Face not recognized. Try again or register first.")


#    # Taking attendence  
# def show_attendance():
#     # Create a new window
#     viewer = tk.Toplevel(root)
#     viewer.title("Today's Attendance")

#     # Table widget
#     tree = ttk.Treeview(viewer, columns=("Name", "Time"), show="headings")
#     tree.heading("Name", text="Name")
#     tree.heading("Time", text="Timestamp")
#     tree.pack(fill="both", expand=True)

#     # Query today's attendance
#     today = datetime.now().date()
#     db.cursor.execute("""
#         SELECT users.name, attendance.timestamp
#         FROM attendance
#         JOIN users ON attendance.user_id = users.id
#         WHERE DATE(attendance.timestamp) = %s
#         ORDER BY attendance.timestamp DESC
#     """, (today,))
#     rows = db.cursor.fetchall()

#     # Populate table
#     for name, timestamp in rows:
#         tree.insert("", "end", values=(name, timestamp.strftime("%H:%M:%S")))

# # Initialize DB
# db = DatabaseManager()

# # Tkinter window
# root = tk.Tk()
# root.title("Face Verification")

# frame = tk.Frame(root, padx=20, pady=20)
# frame.pack()

# tk.Label(frame, text="Face Verification", font=("Verdana", 16, "bold")).pack(pady=10)
# tk.Button(frame, text="Start Verification", bg="darkblue", fg="white", command=verify_user).pack(pady=5)
# tk.Button(frame, text="Start attendence list", bg="darkblue", fg="white", command=show_attendance).pack(pady=5)



# # tk.Label(root, text="Click below to verify your face").pack(pady=10)
# # tk.Button(root, text="Verify & Mark Attendance", command=verify_user).pack(pady=10)

# root.mainloop()
