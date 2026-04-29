import sys
sys.path.insert(0, '.')

from db import get_connection, init_db

try:
    print("Testing database...")
    init_db()
    print("✓ Database initialized")
    
    # Test insert
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)", ("test1", "test1@test.com", "password"))
    conn.commit()
    conn.close()
    print("✓ Insert successful")
    
    # Test query
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=?", ("test1",))
    user = cursor.fetchone()
    conn.close()
    if user:
        print(f"✓ Query successful: {user['username']}")
    else:
        print("✗ User not found after insert")
        
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
