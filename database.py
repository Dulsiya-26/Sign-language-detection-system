import mysql.connector
from mysql.connector import Error

# Default configuration - user can modify according to their MySQL setup
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'root' # Update if MySQL root has a password
}
DB_NAME = 'sign_language_db'

def create_connection(include_db=True):
    """Create a MySQL connection."""
    try:
        config = DB_CONFIG.copy()
        if include_db:
            config['database'] = DB_NAME
            
        connection = mysql.connector.connect(**config)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def init_db():
    """Initialize the database and tables."""
    conn = create_connection(include_db=False)
    if not conn:
        print("Failed to connect to MySQL server. Please ensure it is running and DB_CONFIG is correct.")
        return False
        
    cursor = conn.cursor()
    try:
        # Create database if it doesn't exist
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        cursor.execute(f"USE {DB_NAME}")
        
        # Create Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL
            )
        """)
        
        # Create Detections table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS detections (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                gesture_text TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        
        conn.commit()
        print("Database schema initialized successfully.")
        return True
    except Error as e:
        print(f"Error initializing DB: {e}")
        return False
    finally:
        cursor.close()
        conn.close()

def execute_query(query, params=(), fetch=False, fetch_one=False):
    """Helper function to execute a query securely."""
    conn = create_connection()
    if not conn: return None
    
    cursor = conn.cursor(dictionary=True)
    result = None
    try:
        cursor.execute(query, params)
        if fetch:
            result = cursor.fetchall()
        elif fetch_one:
            result = cursor.fetchone()
        else:
            conn.commit()
            result = cursor.lastrowid
    except Error as e:
        print(f"Query error: {e}")
    finally:
        cursor.close()
        conn.close()
    return result

# Automatically try to initialize on import
if __name__ == '__main__':
    init_db()
