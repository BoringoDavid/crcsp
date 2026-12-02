import bcrypt
from sqlalchemy import text
from database.db_setup import get_engine

def create_users_table():
    """Creates the users table if it doesn't exist."""
    engine = get_engine()
    with engine.connect() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(100) UNIQUE NOT NULL,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255),
                password_hash VARCHAR(255) NOT NULL,
                role VARCHAR(50) NOT NULL,
                sector VARCHAR(100),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """))
        conn.commit()

def get_all_users():
    """Fetches all users from the database."""
    engine = get_engine()
    with engine.connect() as conn:
        result = conn.execute(text("SELECT username, name, email, password_hash, role, sector FROM users ORDER BY username"))
        users = [dict(row._mapping) for row in result]
    return users

def get_user_by_username(username):
    """Fetches a single user's details by username."""
    engine = get_engine()
    with engine.connect() as conn:
        result = conn.execute(text("SELECT * FROM users WHERE username = :username"), {"username": username})
        user = result.fetchone()
    return dict(user._mapping) if user else None

def add_user(username, name, email, password, role, sector=None):
    """Adds a new user to the database."""
    engine = get_engine()
    
    # Check if user exists
    if get_user_by_username(username):
        return False, "Username already exists."
    
    hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    with engine.connect() as conn:
        conn.execute(text("""
            INSERT INTO users (username, name, email, password_hash, role, sector)
            VALUES (:username, :name, :email, :password_hash, :role, :sector)
        """), {
            "username": username,
            "name": name,
            "email": email,
            "password_hash": hashed_pw,
            "role": role,
            "sector": sector
        })
        conn.commit()
    return True, f"User '{username}' created successfully."

def update_user(old_username, new_username, new_name, new_email, role, sector, new_password=None):
    """Updates user details in the database."""
    engine = get_engine()
    
    if old_username != new_username and get_user_by_username(new_username):
        return False, "New username is already taken."
        
    query = """
        UPDATE users 
        SET username = :new_username, name = :name, email = :email, role = :role, sector = :sector
    """
    params = {
        "new_username": new_username,
        "name": new_name,
        "email": new_email,
        "role": role,
        "sector": sector,
        "old_username": old_username
    }
    
    if new_password:
        hashed_pw = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        query += ", password_hash = :password_hash"
        params["password_hash"] = hashed_pw
        
    query += " WHERE username = :old_username"
    
    with engine.connect() as conn:
        conn.execute(text(query), params)
        conn.commit()
        
    return True, "User updated successfully."

def delete_user(username):
    """Deletes a user from the database."""
    engine = get_engine()
    with engine.connect() as conn:
        conn.execute(text("DELETE FROM users WHERE username = :username"), {"username": username})
        conn.commit()
    return True, f"User '{username}' deleted."