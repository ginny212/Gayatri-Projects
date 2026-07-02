from flask import Flask, render_template, request, jsonify, flash, redirect, url_for, session
import pandas as pd
import numpy as np
import joblib
import os
from datetime import datetime
import json
import warnings
import webbrowser
import threading
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

# Suppress sklearn version warnings
warnings.filterwarnings('ignore', category=UserWarning, module='sklearn')

DB_PATH = 'processed_data/roommate_app.db'

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'fallback-dev-key')

# Database connection helper
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

class RoommateMatchingApp:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.label_encoders = {}
        self.feature_columns = []
        self.feature_index_map = {}  # pre-built index lookup
        self.candidates_df = None    # cached candidate data
        self.load_model_components()
    
    def load_model_components(self):
        """Load trained model and preprocessing components"""
        try:
            if os.path.exists('models/best_model.pkl'):
                self.model = joblib.load('models/best_model.pkl')
                print("✓ Model loaded successfully")
            
            if os.path.exists('processed_data/scaler.pkl'):
                self.scaler = joblib.load('processed_data/scaler.pkl')
                print("✓ Scaler loaded successfully")
            
            if os.path.exists('processed_data/label_encoders.pkl'):
                self.label_encoders = joblib.load('processed_data/label_encoders.pkl')
                print("✓ Label encoders loaded successfully")
            
            if os.path.exists('models/feature_columns.json'):
                with open('models/feature_columns.json', 'r') as f:
                    self.feature_columns = json.load(f)
                self.feature_index_map = {col: i for i, col in enumerate(self.feature_columns)}
                print("✓ Feature columns loaded successfully")
            elif os.path.exists('models/model_metadata.csv'):
                metadata = pd.read_csv('models/model_metadata.csv')
                self.feature_columns = list(metadata.columns) if 'feature_count' in metadata.columns else []
                self.feature_index_map = {col: i for i, col in enumerate(self.feature_columns)}
                print("✓ Model metadata loaded successfully")

            # Cache candidate data at startup
            candidate_path = 'processed_data/processed_mumbai_data.csv'
            if os.path.exists(candidate_path):
                self.candidates_df = pd.read_csv(candidate_path)
                print("✓ Candidate data cached successfully")
        except Exception as e:
            print(f"⚠ Warning: Could not load model components: {str(e)}")
            print("Using fallback mode with sample predictions")
    
    def preprocess_user_input(self, user_data):
        """Preprocess user input for model prediction"""
        try:
            # Create feature vector
            feature_vector = np.zeros(len(self.feature_columns))
            
            # Map user inputs to encoded features using pre-built index map
            for key, value in user_data.items():
                encoded_key = key + '_encoded'
                if encoded_key in self.feature_index_map and key in self.label_encoders:
                    try:
                        encoded_value = self.label_encoders[key].transform([str(value)])[0]
                        feature_vector[self.feature_index_map[encoded_key]] = encoded_value
                    except ValueError:
                        feature_vector[self.feature_index_map[encoded_key]] = 0

            # Handle numerical features
            if 'rent_budget_encoded' in self.feature_index_map:
                feature_vector[self.feature_index_map['rent_budget_encoded']] = \
                    self._encode_rent_budget(user_data.get('rent_budget', '₹10,000–₹15,000'))

            if 'max_rent_budget_encoded' in self.feature_index_map:
                feature_vector[self.feature_index_map['max_rent_budget_encoded']] = \
                    self._encode_rent_budget(user_data.get('max_rent_budget', '₹15,000–₹20,000'))

            # Calculate composite scores using index map
            score_groups = {
                'lifestyle_score': ['bedtime_encoded', 'sleep_type_encoded', 'cleaning_freq_encoded',
                                    'tidiness_encoded', 'living_env_encoded', 'guests_encoded'],
                'personality_score': ['intro_extro_encoded', 'social_activity_encoded', 'routine_pref_encoded',
                                      'conflict_response_encoded', 'stress_response_encoded'],
                'financial_score': ['rent_budget_encoded', 'max_rent_budget_encoded', 'utility_split_encoded',
                                    'expense_attitude_encoded', 'finance_pref_encoded']
            }
            for score_key, features in score_groups.items():
                if score_key in self.feature_index_map:
                    vals = [feature_vector[self.feature_index_map[f]] for f in features if f in self.feature_index_map]
                    if vals:
                        feature_vector[self.feature_index_map[score_key]] = np.mean(vals)
            
            # Scale features if scaler is available
            if self.scaler is not None:
                feature_vector = self.scaler.transform(feature_vector.reshape(1, -1))[0]
            
            return feature_vector
        
        except Exception as e:
            print(f"Error preprocessing user input: {str(e)}")
            return None
    
    def _encode_rent_budget(self, budget_str):
        """Convert rent budget string to numerical value"""
        budget_mapping = {
            '< ₹5,000': 2500,
            '₹5,000–₹10,000': 7500,
            '₹10,000–₹15,000': 12500,
            '₹15,000–₹20,000': 17500,
            '₹20,000–₹30,000': 25000,
            '₹20,000+': 25000,
            '> ₹30,000': 35000
        }
        return budget_mapping.get(budget_str, 15000)
    
    def predict_compatibility(self, user_data):
        """Predict compatibility using trained model"""
        if self.model is not None:
            try:
                feature_vector = self.preprocess_user_input(user_data)
                if feature_vector is not None:
                    proba = self.model.predict_proba(feature_vector.reshape(1, -1))[0]
                    score = float(proba[1])
                    return {
                        'compatibility_score': score,
                        'is_compatible': bool(score > 0.7),
                        'confidence': float(max(proba))
                    }
            except Exception as e:
                print(f"Prediction error: {str(e)}")
        
        # Fallback to sample prediction
        score = np.random.uniform(0.6, 0.9)
        return {
            'compatibility_score': float(score),
            'is_compatible': bool(score > 0.7),
            'confidence': float(np.random.uniform(0.7, 0.95))
        }
    
    def find_matches(self, user_data, candidate_data_path='processed_data/processed_mumbai_data.csv'):
        """Find compatible roommates using cached candidate data"""
        if self.candidates_df is not None and self.model is not None:
            try:
                return self._simple_matching(user_data, self.candidates_df)
            except Exception as e:
                print(f"Matching error: {str(e)}")
        return self._generate_sample_matches(user_data)
    
    def _generate_sample_matches(self, user_data):
        """Generate sample matches when no data available"""
        locations = ['Andheri', 'Bandra', 'Powai', 'Chembur', 'Lower Parel']
        budgets = ['₹10,000–₹15,000', '₹15,000–₹20,000', '₹20,000–₹30,000']
        
        matches = []
        for i, location in enumerate(locations):
            matches.append({
                'id': i + 1,
                'similarity_score': np.random.uniform(0.6, 0.95),
                'location': location,
                'rent_budget': np.random.choice(budgets),
                'lifestyle_score': np.random.uniform(6.5, 9.5)
            })
        
        # Sort by similarity score
        matches.sort(key=lambda x: x['similarity_score'], reverse=True)
        return matches
    
    def _simple_matching(self, user_data, candidates):
        """Vectorized matching based on location and budget"""
        user_location = user_data.get('preferred_location')
        user_budget = user_data.get('rent_budget')

        scores = pd.Series(0.5, index=candidates.index)
        if 'preferred_location' in candidates.columns:
            scores += (candidates['preferred_location'] == user_location) * 0.3
        if 'rent_budget' in candidates.columns:
            scores += (candidates['rent_budget'] == user_budget) * 0.2

        mask = scores > 0.6
        filtered = candidates[mask].copy()
        filtered['_score'] = scores[mask]
        filtered = filtered.nlargest(10, '_score')

        if filtered.empty:
            return self._generate_sample_matches(user_data)

        return [
            {
                'id': int(idx),
                'similarity_score': float(row['_score']),
                'location': row.get('preferred_location', 'Unknown'),
                'rent_budget': row.get('rent_budget', 'Unknown'),
                'lifestyle_score': float(row.get('lifestyle_score', 7.0))
            }
            for idx, row in filtered.iterrows()
        ]

# Initialize the matching app
matching_app = RoommateMatchingApp()

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/onboard')
def onboard():
    """Onboarding and registration page"""
    return render_template('onboard.html')

@app.route('/profile')
def profile():
    """User profile / dashboard redirect"""
    if 'user_id' not in session:
        return redirect(url_for('onboard'))
    return render_template('dashboard.html')

# API Endpoints for Dashboard

@app.route('/api/me')
def api_me():
    """Get active user profile info"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],))
    user = cursor.fetchone()
    conn.close()
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
        
    return jsonify({
        'id': user['id'],
        'username': user['username'],
        'fullname': user['fullname'],
        'avatar': user['avatar'],
        'age': user['age'],
        'gender': user['gender'],
        'occupation': user['occupation'],
        'bio': user['bio'],
        'bedtime': user['bedtime'],
        'sleep_type': user['sleep_type'],
        'cleaning_freq': user['cleaning_freq'],
        'tidiness': user['tidiness'],
        'living_env': user['living_env'],
        'guests': user['guests'],
        'intro_extro': user['intro_extro'],
        'social_activity': user['social_activity'],
        'routine_pref': user['routine_pref'],
        'conflict_response': user['conflict_response'],
        'rent_budget': user['rent_budget'],
        'max_rent_budget': user['max_rent_budget'],
        'preferred_location': user['preferred_location'],
        'hobby': user['hobby'],
        'working_status': user['working_status']
    })

@app.route('/api/register', methods=['POST'])
def api_register():
    """Handles onboarding registration and questionnaire submission"""
    try:
        username = request.form.get('username')
        password = request.form.get('password')
        fullname = request.form.get('fullname')
        age = int(request.form.get('age', 22))
        gender = request.form.get('gender', 'Male')
        occupation = request.form.get('occupation', 'Student')
        bio = request.form.get('bio', '')

        # Questionnaire preferences (with fallback defaults)
        bedtime = request.form.get('bedtime', '10 PM – 12 AM')
        sleep_type = request.form.get('sleep_type', 'Early riser')
        cleaning_freq = request.form.get('cleaning_freq', 'Weekly')
        tidiness = request.form.get('tidiness', 'Somewhat tidy')
        living_env = request.form.get('living_env', 'Quiet')
        guests = request.form.get('guests', 'Rarely/Never')
        intro_extro = request.form.get('intro_extro', 'Introvert')
        social_activity = request.form.get('social_activity', 'Few times a week')
        routine_pref = request.form.get('routine_pref', 'Flexible')
        conflict_response = request.form.get('conflict_response', 'Talk it out calmly')
        rent_budget = request.form.get('rent_budget', '₹10,000–₹15,000')
        max_rent_budget = request.form.get('max_rent_budget', '₹15,000–₹20,000')
        preferred_location = request.form.get('preferred_location', 'Powai')
        hobby = request.form.get('hobby', 'Reading')
        working_status = request.form.get('working_status', 'Yes')

        # Handle Profile Picture
        avatar_path = None
        if 'avatar' in request.files:
            file = request.files['avatar']
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                unique_filename = f"user_{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
                upload_folder = 'static/uploads'
                os.makedirs(upload_folder, exist_ok=True)
                file.save(os.path.join(upload_folder, unique_filename))
                avatar_path = f"/static/uploads/{unique_filename}"
        
        if not avatar_path:
            # Fallback based on gender
            if gender == 'Female':
                avatar_path = '/static/avatar_anjali.png'
            else:
                avatar_path = '/static/avatar_rohan.png'

        hashed_pw = generate_password_hash(password)

        conn = get_db()
        cursor = conn.cursor()
        
        # Save user to DB
        cursor.execute("""
        INSERT INTO users (
            username, password, fullname, avatar, age, gender, occupation, bio,
            bedtime, sleep_type, cleaning_freq, tidiness, living_env, guests,
            intro_extro, social_activity, routine_pref, conflict_response,
            rent_budget, max_rent_budget, preferred_location, hobby, working_status,
            is_candidate
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0);
        """, (
            username, hashed_pw, fullname, avatar_path, age, gender, occupation, bio,
            bedtime, sleep_type, cleaning_freq, tidiness, living_env, guests,
            intro_extro, social_activity, routine_pref, conflict_response,
            rent_budget, max_rent_budget, preferred_location, hobby, working_status
        ))
        
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()

        session['user_id'] = user_id
        flash('Registration completed successfully!', 'success')
        return redirect(url_for('profile'))

    except Exception as e:
        print(f"Registration Error: {str(e)}")
        flash(f"Error registering user: {str(e)}", 'error')
        return redirect(url_for('onboard'))

@app.route('/api/candidates')
def api_candidates():
    """Fetch un-swiped candidates sorted by compatibility similarity"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    conn = get_db()
    cursor = conn.cursor()
    
    # Get active user profile
    cursor.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],))
    user = cursor.fetchone()
    
    if not user:
        conn.close()
        return jsonify({'error': 'User not found'}), 404

    # Get already swiped candidate IDs
    cursor.execute("SELECT candidate_id FROM swipes WHERE user_id = ?", (user['id'],))
    swiped_ids = [row['candidate_id'] for row in cursor.fetchall()]
    
    # Query candidates excluding swiped ones
    query = "SELECT * FROM users WHERE is_candidate = 1"
    params = []
    if swiped_ids:
        query += " AND id NOT IN (" + ",".join(["?"] * len(swiped_ids)) + ")"
        params = swiped_ids
        
    cursor.execute(query, params)
    candidates = cursor.fetchall()
    conn.close()

    # Calculate blended similarity scores using ML model + custom matches
    processed_candidates = []
    for cand in candidates:
        cand_dict = {
            'bedtime': cand['bedtime'],
            'sleep_type': cand['sleep_type'],
            'cleaning_freq': cand['cleaning_freq'],
            'tidiness': cand['tidiness'],
            'living_env': cand['living_env'],
            'guests': cand['guests'],
            'intro_extro': cand['intro_extro'],
            'social_activity': cand['social_activity'],
            'routine_pref': cand['routine_pref'],
            'conflict_response': cand['conflict_response'],
            'rent_budget': cand['rent_budget'],
            'max_rent_budget': cand['max_rent_budget'],
            'preferred_location': cand['preferred_location'],
            'hobby': cand['hobby'],
            'working_status': cand['working_status']
        }
        
        # ML prediction compatibility score
        result = matching_app.predict_compatibility(cand_dict)
        model_score = result.get('compatibility_score', 0.5)
        
        # Add profile matching overlap bonuses
        bonus = 0.0
        if cand['preferred_location'] == user['preferred_location']:
            bonus += 0.2
        if cand['rent_budget'] == user['rent_budget']:
            bonus += 0.1
        if cand['cleaning_freq'] == user['cleaning_freq']:
            bonus += 0.08
        if cand['bedtime'] == user['bedtime']:
            bonus += 0.06
            
        similarity = min(0.98, model_score + bonus)

        processed_candidates.append({
            'id': cand['id'],
            'fullname': cand['fullname'],
            'avatar': cand['avatar'],
            'age': cand['age'],
            'gender': cand['gender'],
            'occupation': cand['occupation'],
            'bio': cand['bio'],
            'bedtime': cand['bedtime'],
            'cleaning_freq': cand['cleaning_freq'],
            'rent_budget': cand['rent_budget'],
            'similarity': similarity
        })
        
    # Sort candidates by similarity
    processed_candidates.sort(key=lambda x: x['similarity'], reverse=True)
    
    return jsonify({'candidates': processed_candidates})

@app.route('/api/swipe', methods=['POST'])
def api_swipe():
    """Logs a user's swipe (like or pass). Auto-matches if score is high."""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    data = request.json
    candidate_id = data.get('candidate_id')
    action = data.get('action')
    
    if not candidate_id or not action:
        return jsonify({'error': 'Missing candidate_id or action'}), 400
        
    conn = get_db()
    cursor = conn.cursor()
    
    # Save the swipe
    try:
        cursor.execute("""
        INSERT INTO swipes (user_id, candidate_id, action) 
        VALUES (?, ?, ?)
        ON CONFLICT(user_id, candidate_id) DO UPDATE SET action=excluded.action;
        """, (session['user_id'], candidate_id, action))
    except Exception as e:
        conn.close()
        return jsonify({'error': str(e)}), 500

    match_created = False
    candidate_info = None

    if action == 'like':
        # Retrieve candidate profile
        cursor.execute("SELECT * FROM users WHERE id = ?", (candidate_id,))
        cand = cursor.fetchone()
        
        # Calculate similarity score
        cursor.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],))
        user = cursor.fetchone()
        
        if cand and user:
            # We automatically match high compatibility scores to trigger matches
            # Let's say if similarity is > 75%, mock candidate likes back!
            cand_dict = {
                'bedtime': cand['bedtime'],
                'sleep_type': cand['sleep_type'],
                'cleaning_freq': cand['cleaning_freq'],
                'tidiness': cand['tidiness'],
                'living_env': cand['living_env'],
                'guests': cand['guests'],
                'intro_extro': cand['intro_extro'],
                'social_activity': cand['social_activity'],
                'routine_pref': cand['routine_pref'],
                'conflict_response': cand['conflict_response'],
                'rent_budget': cand['rent_budget'],
                'max_rent_budget': cand['max_rent_budget'],
                'preferred_location': cand['preferred_location'],
                'hobby': cand['hobby'],
                'working_status': cand['working_status']
            }
            res = matching_app.predict_compatibility(cand_dict)
            score = res.get('compatibility_score', 0.5)
            
            # Check matching location/budget for bonus
            if cand['preferred_location'] == user['preferred_location'] or score > 0.70:
                # Mock mutual like in swipes
                cursor.execute("""
                INSERT OR IGNORE INTO swipes (user_id, candidate_id, action)
                VALUES (?, ?, 'like');
                """, (candidate_id, session['user_id']))
                match_created = True
                candidate_info = {
                    'id': cand['id'],
                    'fullname': cand['fullname'],
                    'avatar': cand['avatar']
                }

    conn.commit()
    conn.close()
    
    return jsonify({
        'status': 'logged',
        'match': match_created,
        'candidate': candidate_info
    })

@app.route('/api/matches')
def api_matches():
    """Retrieve mutual roommate matches for logged in user"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    conn = get_db()
    cursor = conn.cursor()
    
    # Get user profile
    cursor.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],))
    user = cursor.fetchone()
    
    # Find matching candidate profiles where both swiped like
    cursor.execute("""
    SELECT u.* FROM users u
    JOIN swipes s1 ON s1.candidate_id = u.id AND s1.user_id = ? AND s1.action = 'like'
    JOIN swipes s2 ON s2.candidate_id = ? AND s2.user_id = u.id AND s2.action = 'like'
    WHERE u.is_candidate = 1
    """, (session['user_id'], session['user_id']))
    
    matches = cursor.fetchall()
    conn.close()

    result = []
    for m in matches:
        # Calculate similarity for displaying match percentage
        cand_dict = {
            'bedtime': m['bedtime'],
            'sleep_type': m['sleep_type'],
            'cleaning_freq': m['cleaning_freq'],
            'tidiness': m['tidiness'],
            'living_env': m['living_env'],
            'guests': m['guests'],
            'intro_extro': m['intro_extro'],
            'social_activity': m['social_activity'],
            'routine_pref': m['routine_pref'],
            'conflict_response': m['conflict_response'],
            'rent_budget': m['rent_budget'],
            'max_rent_budget': m['max_rent_budget'],
            'preferred_location': m['preferred_location'],
            'hobby': m['hobby'],
            'working_status': m['working_status']
        }
        res = matching_app.predict_compatibility(cand_dict)
        model_score = res.get('compatibility_score', 0.5)
        
        bonus = 0.0
        if m['preferred_location'] == user['preferred_location']:
            bonus += 0.2
        if m['rent_budget'] == user['rent_budget']:
            bonus += 0.1
            
        similarity = min(0.98, model_score + bonus)

        result.append({
            'id': m['id'],
            'fullname': m['fullname'],
            'avatar': m['avatar'],
            'similarity': similarity
        })
        
    return jsonify(result)

@app.route('/api/chats/<int:match_id>', methods=['GET', 'POST'])
def api_chats(match_id):
    """Retrieve chat message logs or save a new user message"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    conn = get_db()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        data = request.json
        message_text = data.get('message')
        if not message_text:
            conn.close()
            return jsonify({'error': 'Empty message'}), 400
            
        cursor.execute("""
        INSERT INTO chats (sender_id, receiver_id, message)
        VALUES (?, ?, ?)
        """, (session['user_id'], match_id, message_text))
        conn.commit()
        conn.close()
        return jsonify({'status': 'sent'})
        
    else:
        # GET message log
        cursor.execute("""
        SELECT * FROM chats 
        WHERE (sender_id = ? AND receiver_id = ?) 
           OR (sender_id = ? AND receiver_id = ?)
        ORDER BY timestamp ASC
        """, (session['user_id'], match_id, match_id, session['user_id']))
        
        messages = cursor.fetchall()
        conn.close()
        
        log = []
        for m in messages:
            log.append({
                'id': m['id'],
                'sender_id': m['sender_id'],
                'receiver_id': m['receiver_id'],
                'message': m['message'],
                'timestamp': m['timestamp']
            })
        return jsonify(log)

@app.route('/api/chats/<int:match_id>/reply', methods=['POST'])
def api_chats_reply(match_id):
    """Triggers an automated roommate chat response after delay"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    conn = get_db()
    cursor = conn.cursor()
    
    # Retrieve match user info
    cursor.execute("SELECT * FROM users WHERE id = ?", (match_id,))
    match_user = cursor.fetchone()
    
    if not match_user:
        conn.close()
        return jsonify({'error': 'Match not found'}), 404
        
    # Get last message user sent to match
    cursor.execute("""
    SELECT message FROM chats 
    WHERE sender_id = ? AND receiver_id = ? 
    ORDER BY timestamp DESC LIMIT 1
    """, (session['user_id'], match_id))
    last_msg_row = cursor.fetchone()
    last_msg = last_msg_row['message'].lower() if last_msg_row else ""
    
    # Generate contextual responses
    name = match_user['fullname'].split(' ')[0]
    hobby = match_user['hobby']
    location = match_user['preferred_location']
    
    if "hello" in last_msg or "hey" in last_msg or "hi" in last_msg:
        reply = f"Hey! Nice to match with you. I'm {name}. I saw we have a super high compatibility score! How are you?"
    elif "rent" in last_msg or "budget" in last_msg or "cost" in last_msg or "rupee" in last_msg:
        reply = f"Yes, my budget is around {match_user['rent_budget']}. I want to split utilities equally too. Does that work for you?"
    elif "where" in last_msg or "location" in last_msg or "area" in last_msg or "place" in last_msg:
        reply = f"I prefer finding a place around {location} West. It's much closer to transit options. How about you?"
    elif "clean" in last_msg or "mess" in last_msg or "tidy" in last_msg:
        reply = f"I clean {match_user['cleaning_freq'].lower()}! I definitely prefer keeping shared areas tidy. Glad we agree on that."
    else:
        replies = [
            f"Hey! I'm planning to move next month. I love {hobby.lower()} in my free time. When are you looking to rent?",
            f"Hi there! I'm pretty quiet during the week because of work. Do you want to meet up this weekend to discuss flat hunting?",
            f"Awesome matching with you! Let me know if you want to look at some 2BHK listings together around {location}."
        ]
        reply = random.choice(replies)
        
    # Save roommate message
    cursor.execute("""
    INSERT INTO chats (sender_id, receiver_id, message)
    VALUES (?, ?, ?)
    """, (match_id, session['user_id'], reply))
    
    conn.commit()
    conn.close()
    
    return jsonify({'status': 'replied', 'message': reply})

import random

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': matching_app.model is not None,
        'timestamp': datetime.now(tz=datetime.now().astimezone().tzinfo).isoformat()
    })

@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', 
                         error_code=404, 
                         error_message="Page not found"), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('error.html', 
                         error_code=500, 
                         error_message="Internal server error"), 500

def open_browser():
    """Open browser after a short delay"""
    import time
    time.sleep(1.5)  # Wait for server to start
    webbrowser.open('http://127.0.0.1:5002')

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('models', exist_ok=True)
    os.makedirs('processed_data', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    print("\n" + "="*50)
    print("🏠 MUMBAI ROOMMATE FINDER")
    print("="*50)
    print("🚀 Starting Flask application...")
    print("🌐 Server: http://localhost:5002")
    print("📊 Features:")
    print("   • AI-powered roommate matching")
    print("   • Compatibility analysis")
    print("   • Location-based matching")
    print("="*50)
    
    # Start browser in a separate thread
    threading.Thread(target=open_browser, daemon=True).start()
    
    # Run the app
    debug_mode = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    host = os.environ.get('FLASK_HOST', '127.0.0.1')
    app.run(debug=debug_mode, host=host, port=5002, use_reloader=False)