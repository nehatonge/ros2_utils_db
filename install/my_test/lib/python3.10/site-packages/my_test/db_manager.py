import sqlite3
import yaml


class CalibrationDB:

    def __init__(self, config_file):

        with open(config_file, "r") as f:
            config = yaml.safe_load(f)

        self.project = config["project"]

        # frame_id optional
        self.frame_id = config.get("frame_id", None)

        db_path = config["database"]["path"]

        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()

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


    def declare_parameter_in_db(self, param_name, default_value):

        if self.frame_id is None:

            self.cursor.execute("""
            SELECT value FROM calibration_history
            WHERE project=? AND frame_id IS NULL AND param_name=?
            ORDER BY id DESC LIMIT 1
            """, (self.project, param_name))

        else:

            self.cursor.execute("""
            SELECT value FROM calibration_history
            WHERE project=? AND frame_id=? AND param_name=?
            ORDER BY id DESC LIMIT 1
            """, (self.project, self.frame_id, param_name))

        result = self.cursor.fetchone()

        if result is None:

            self.update_param(param_name, default_value)
            return default_value

        return result[0]


    def update_param(self, param_name, value):

        self.cursor.execute("""
        INSERT INTO calibration_history
        (project, frame_id, param_name, value)
        VALUES (?, ?, ?, ?)
        """, (self.project, self.frame_id, param_name, value))

        self.conn.commit()


    def load_params(self):

        if self.frame_id is None:

            self.cursor.execute("""
            SELECT param_name, value
            FROM calibration_history
            WHERE project=? AND frame_id IS NULL
            ORDER BY id ASC
            """, (self.project,))

        else:

            self.cursor.execute("""
            SELECT param_name, value
            FROM calibration_history
            WHERE project=? AND frame_id=?
            ORDER BY id ASC
            """, (self.project, self.frame_id))

        return self.cursor.fetchall()