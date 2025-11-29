import sqlite3
import os
import hashlib
from utils.logger import setup_logger

logger = setup_logger(__name__)

class Database:
    def __init__(self, db_path="data/database/ftp_users.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.init_db()
    
    def init_db(self):
        """Initialize database tables"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS ftp_users (
                    id INTEGER PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info("Database initialized")
        except Exception as e:
            logger.error(f"Database init error: {str(e)}")
    
    def hash_password(self, password):
        """Hash password"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def add_user(self, username, password):
        """Add FTP user"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            hashed_pwd = self.hash_password(password)
            cursor.execute('INSERT INTO ftp_users (username, password) VALUES (?, ?)',
                         (username, hashed_pwd))
            conn.commit()
            conn.close()
            logger.info(f"FTP user added: {username}")
            return True
        except sqlite3.IntegrityError:
            logger.error(f"User already exists: {username}")
            return False
        except Exception as e:
            logger.error(f"Add user error: {str(e)}")
            return False
    
    def verify_user(self, username, password):
        """Verify FTP user credentials"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            hashed_pwd = self.hash_password(password)
            cursor.execute('SELECT * FROM ftp_users WHERE username = ? AND password = ?',
                         (username, hashed_pwd))
            user = cursor.fetchone()
            conn.close()
            
            return user is not None
        except Exception as e:
            logger.error(f"Verify user error: {str(e)}")
            return False
    
    def get_all_users(self):
        """Get all FTP users"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT username, created_at FROM ftp_users')
            users = cursor.fetchall()
            conn.close()
            
            return users
        except Exception as e:
            logger.error(f"Get users error: {str(e)}")
            return []
    
    def delete_user(self, username):
        """Delete FTP user"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('DELETE FROM ftp_users WHERE username = ?', (username,))
            conn.commit()
            conn.close()
            logger.info(f"FTP user deleted: {username}")
            return True
        except Exception as e:
            logger.error(f"Delete user error: {str(e)}")
            return False