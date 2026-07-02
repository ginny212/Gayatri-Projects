import sqlite3
import pandas as pd
import numpy as np
import os
import random

DB_PATH = 'processed_data/roommate_app.db'
CSV_PATH = 'mumbai_roommate_dataset.csv'

FEMALE_NAMES = [
    "Anjali", "Priya", "Sneha", "Neha", "Divya", "Pooja", "Riya", "Kavita", 
    "Shreya", "Aditi", "Tanvi", "Aisha", "Kiara", "Meera", "Nikita", "Ishita", 
    "Ritu", "Ananya", "Swati", "Preeti", "Kiran", "Kriti", "Payal", "Shikha"
]

MALE_NAMES = [
    "Rohan", "Vikram", "Amit", "Kabir", "Dev", "Rahul", "Abhishek", "Varun", 
    "Siddharth", "Kunal", "Arjun", "Yash", "Aditya", "Gaurav", "Karan", "Vivek", 
    "Akash", "Sameer", "Rohit", "Manish", "Piyush", "Rishabh", "Deepak", "Sanjay"
]

OCCUPATIONS = [
    "Software Engineer", "College Student", "UI Designer", "Financial Analyst", 
    "Marketing Specialist", "Data Scientist", "Content Writer", "Graduate Student", 
    "HR Executive", "Architect", "Consultant", "Research Scholar"
]

BIOS = [
    "Looking for a chill roommate. I value clean shared spaces and mutual respect.",
    "Easy-going person seeking a quiet and clean place to live. Let's connect!",
    "Young professional working in Mumbai. Love listening to music, cooking, and exploring the city on weekends.",
    "Student looking for a shared apartment in a good locality. I'm tidy, quiet, and friendly.",
    "Passionate about fitness and outdoor sports. Looking for a roommate with similar vibes and healthy routine.",
    "Introverted but friendly. I mostly keep to myself and study/work, but always up for a good conversation.",
    "Enthusiastic home cook and movie buff. Looking for a neat space with friendly flatmates.",
    "Quiet, organized, and focused. I work long hours, so looking for a serene space to unwind."
]

def init_db():
    print("Initializing SQLite Database...")
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    # Create Users Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        fullname TEXT,
        avatar TEXT,
        age INTEGER,
        gender TEXT,
        occupation TEXT,
        bio TEXT,
        
        -- Profile features
        bedtime TEXT,
        sleep_type TEXT,
        cleaning_freq TEXT,
        tidiness TEXT,
        living_env TEXT,
        guests TEXT,
        intro_extro TEXT,
        social_activity TEXT,
        routine_pref TEXT,
        conflict_response TEXT,
        rent_budget TEXT,
        max_rent_budget TEXT,
        preferred_location TEXT,
        hobby TEXT,
        working_status TEXT,
        
        is_candidate INTEGER DEFAULT 0
    );
    """)
    
    # Create Swipes Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS swipes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        candidate_id INTEGER NOT NULL,
        action TEXT NOT NULL, -- 'like' or 'pass'
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY(candidate_id) REFERENCES users(id) ON DELETE CASCADE,
        UNIQUE(user_id, candidate_id)
    );
    """)
    
    # Create Chats Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sender_id INTEGER NOT NULL,
        receiver_id INTEGER NOT NULL,
        message TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(sender_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY(receiver_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)
    
    conn.commit()
    print("Database tables created successfully.")
    
    # Seed mock candidate users
    cursor.execute("SELECT COUNT(*) FROM users WHERE is_candidate = 1")
    count = cursor.fetchone()[0]
    
    if count == 0:
        seed_candidates(conn)
    else:
        print(f"Candidates already seeded ({count} profiles present).")
        
    conn.close()

def seed_candidates(conn):
    print("Seeding candidates from roommate dataset...")
    if not os.path.exists(CSV_PATH):
        print(f"Error: {CSV_PATH} not found. Cannot seed candidates.")
        return
        
    df = pd.read_csv(CSV_PATH)
    cursor = conn.cursor()
    
    # Drop rows with missing values in key fields
    key_fields = ['bedtime', 'sleep_type', 'cleaning_freq', 'tidiness', 'living_env', 
                  'guests', 'intro_extro', 'social_activity', 'routine_pref', 
                  'conflict_response', 'rent_budget', 'max_rent_budget', 
                  'preferred_location', 'hobby', 'working_status']
    df_clean = df.dropna(subset=key_fields).copy()
    
    if len(df_clean) == 0:
        # Fallback to general df
        df_clean = df.copy()
        for col in key_fields:
            df_clean[col] = df_clean[col].fillna("Unknown")
            
    print(f"Clean rows available for seeding: {len(df_clean)}")
    
    # Select up to 100 profiles for mock candidates
    seed_count = min(100, len(df_clean))
    df_seed = df_clean.sample(n=seed_count, random_state=42)
    
    candidate_records = []
    
    for idx, row in df_seed.iterrows():
        # Generate mock details
        gender = random.choice(["Male", "Female"])
        if gender == "Female":
            name = random.choice(FEMALE_NAMES) + " " + random.choice(["K.", "S.", "M.", "N.", "P."])
            # Alternate female avatars
            avatar = "/static/avatar_anjali.png" if idx % 2 == 0 else "/static/avatar_priya.png"
        else:
            name = random.choice(MALE_NAMES) + " " + random.choice(["S.", "J.", "K.", "R.", "V."])
            # Alternate male avatars
            avatar = "/static/avatar_rohan.png" if idx % 2 == 0 else "/static/avatar_vikram.png"
            
        username = f"candidate_{idx}_{random.randint(100,999)}"
        password = "pbkdf2:sha256:260000$mockcandidatepassword" # mock hashed password
        age = random.randint(20, 29)
        occupation = random.choice(OCCUPATIONS)
        bio = random.choice(BIOS)
        
        record = (
            username, password, name, avatar, age, gender, occupation, bio,
            row.get('bedtime', '10 PM – 12 AM'),
            row.get('sleep_type', 'Early riser'),
            row.get('cleaning_freq', 'Weekly'),
            row.get('tidiness', 'Somewhat tidy'),
            row.get('living_env', 'Quiet'),
            row.get('guests', 'Rarely/Never'),
            row.get('intro_extro', 'Introvert'),
            row.get('social_activity', 'Few times a week'),
            row.get('routine_pref', 'Flexible'),
            row.get('conflict_response', 'Talk it out calmly'),
            row.get('rent_budget', '₹10,000–₹15,000'),
            row.get('max_rent_budget', '₹15,000–₹20,000'),
            row.get('preferred_location', 'Andheri'),
            row.get('hobby', 'Reading'),
            row.get('working_status', 'Yes'),
            1 # is_candidate = 1
        )
        candidate_records.append(record)
        
    cursor.executemany("""
    INSERT INTO users (
        username, password, fullname, avatar, age, gender, occupation, bio,
        bedtime, sleep_type, cleaning_freq, tidiness, living_env, guests,
        intro_extro, social_activity, routine_pref, conflict_response,
        rent_budget, max_rent_budget, preferred_location, hobby, working_status,
        is_candidate
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, candidate_records)
    
    conn.commit()
    print(f"Successfully seeded {len(candidate_records)} candidates into the database.")

if __name__ == '__main__':
    init_db()
