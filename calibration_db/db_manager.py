import sqlite3
import os


class CalibrationDB:

    def __init__(self, project, frame_id):

        ros_home = os.path.expanduser("~/.ros")
        db_path = os.path.join(ros_home, "calibration.db")

        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()

        self.project = project
        self.frame_id = frame_id

        self.init_database()


    def init_database(self):

        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS calibration_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project TEXT,
            frame_id TEXT,
            param_name TEXT,
            value REAL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)

        self.conn.commit()


    def save_param(self, param_name, value):

        self.cursor.execute("""
        INSERT INTO calibration_history
        (project, frame_id, param_name, value)
        VALUES (?, ?, ?, ?)
        """, (self.project, self.frame_id, param_name, value))

        self.conn.commit()


    def load_params(self):

        self.cursor.execute("""
        SELECT param_name, value
        FROM calibration_history
        WHERE project = ? AND frame_id = ?
        ORDER BY id ASC
        """, (self.project, self.frame_id))

        return self.cursor.fetchall()