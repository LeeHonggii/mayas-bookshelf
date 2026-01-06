import sqlite3

# 데이터베이스 파일 경로
DATABASE_URL = "./db/chroma.db"

def get_db_connection():
    conn = sqlite3.connect(DATABASE_URL)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    conn = get_db_connection()
    cursor = conn.cursor()

    # 'book' 테이블 생성
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS book (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        user_id TEXT,
        illustration_image TEXT,
        created_at DATETIME,
        category TEXT
    )''')

    # 'likes' 테이블 생성
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS likes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        novel_id INTEGER NOT NULL,
        user_id TEXT NOT NULL,
        created_at DATETIME,
        FOREIGN KEY (novel_id) REFERENCES book (id)
    )''')

    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_tables()
