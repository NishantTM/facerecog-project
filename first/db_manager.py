import mysql.connector
import numpy as np
import pickle
import logging

logging.basicConfig(level=logging.INFO)

class DatabaseManager:
    def __init__(self):
        self.conn = mysql.connector.connect(
            host="localhost",
            user="root",        # change to your MySQL user
            password="Nishant123",# change to your MySQL password
            database="face_recog"
        )
        self.cursor = self.conn.cursor()
        self._create_tables()
        logging.info("Database initialized successfully")

    def _create_tables(self):
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) UNIQUE NOT NULL
        )
        """)
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS embeddings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT,
            embedding BLOB,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """)
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """)
        self.conn.commit()

    def save_user(self, name, embedding):
        try:
            self.cursor.execute("INSERT INTO users (name) VALUES (%s)", (name,))
            user_id = self.cursor.lastrowid
        except mysql.connector.errors.IntegrityError:
            self.cursor.execute("SELECT id FROM users WHERE name=%s", (name,))
            user_id = self.cursor.fetchone()[0]

        emb_blob = pickle.dumps(np.array(embedding, dtype=np.float32))
        self.cursor.execute("INSERT INTO embeddings (user_id, embedding) VALUES (%s, %s)", (user_id, emb_blob))
        self.conn.commit()
        logging.info(f"User {name} registered successfully")

    def load_embeddings(self):
        self.cursor.execute("SELECT users.name, embeddings.embedding FROM users JOIN embeddings ON users.id=embeddings.user_id")
        rows = self.cursor.fetchall()
        names, embeddings = [], []
        for name, emb_blob in rows:
            names.append(name)
            embeddings.append(pickle.loads(emb_blob))
        return names, embeddings

    def mark_attendance(self, name):
        self.cursor.execute("SELECT id FROM users WHERE name=%s", (name,))
        user_id = self.cursor.fetchone()[0]
        self.cursor.execute("INSERT INTO attendance (user_id) VALUES (%s)", (user_id,))
        self.conn.commit()
        logging.info(f"Attendance marked for {name}")

db = DatabaseManager()
