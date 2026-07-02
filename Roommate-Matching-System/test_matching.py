#!/usr/bin/env python3
"""
Test Roommate Matching Algorithm
Demonstrates the matching logic with sample users
"""

import pandas as pd
import numpy as np

def calculate_compatibility(user1, user2):
    """Calculate compatibility score between two users"""
    
    score = 0
    max_score = 0
    
    # Lifestyle compatibility (40%)
    lifestyle_factors = {
        'bedtime': 0.15,
        'sleep_type': 0.15,
        'cleaning_freq': 0.10,
        'tidiness': 0.10,
        'living_env': 0.10,
        'guests': 0.08,
    }
    
    for factor, weight in lifestyle_factors.items():
        if user1.get(factor) == user2.get(factor):
            score += weight
        max_score += weight
    
    # Personality compatibility (30%)
    personality_factors = {
        'intro_extro': 0.12,
        'social_activity': 0.10,
        'routine_pref': 0.08,
    }
    
    for factor, weight in personality_factors.items():
        if user1.get(factor) == user2.get(factor):
            score += weight
        max_score += weight
    
    # Budget compatibility (20%)
    budget_match = abs(user1.get('rent_budget', 15000) - user2.get('rent_budget', 15000)) < 5000
    if budget_match:
        score += 0.20
    max_score += 0.20
    
    # Location compatibility (10%)
    if user1.get('preferred_location') == user2.get('preferred_location'):
        score += 0.10
    max_score += 0.10
    
    return (score / max_score) * 100

# Sample users
users = [
    {
        'id': 1,
        'name': 'User A',
        'bedtime': 'Before 10 PM',
        'sleep_type': 'Early riser',
        'cleaning_freq': 'Daily',
        'tidiness': 'Very tidy',
        'living_env': 'Quiet',
        'guests': 'Rarely/Never',
        'intro_extro': 'Introvert',
        'social_activity': 'Low',
        'routine_pref': 'Structured',
        'rent_budget': 15000,
        'preferred_location': 'Andheri'
    },
    {
        'id': 2,
        'name': 'User B',
        'bedtime': 'Before 10 PM',
        'sleep_type': 'Early riser',
        'cleaning_freq': 'Daily',
        'tidiness': 'Very tidy',
        'living_env': 'Quiet',
        'guests': 'Occasionally',
        'intro_extro': 'Introvert',
        'social_activity': 'Low',
        'routine_pref': 'Structured',
        'rent_budget': 16000,
        'preferred_location': 'Andheri'
    },
    {
        'id': 3,
        'name': 'User C',
        'bedtime': 'After 12 AM',
        'sleep_type': 'Night owl',
        'cleaning_freq': 'Occasionally',
        'tidiness': 'Not very tidy',
        'living_env': 'Lively',
        'guests': 'Frequently',
        'intro_extro': 'Extrovert',
        'social_activity': 'High',
        'routine_pref': 'Flexible',
        'rent_budget': 25000,
        'preferred_location': 'Bandra'
    },
    {
        'id': 4,
        'name': 'User D',
        'bedtime': '10 PM – 12 AM',
        'sleep_type': 'Early riser',
        'cleaning_freq': 'Weekly',
        'tidiness': 'Somewhat tidy',
        'living_env': 'Depends on mood',
        'guests': 'Occasionally',
        'intro_extro': 'Ambivert',
        'social_activity': 'Medium',
        'routine_pref': 'Flexible',
        'rent_budget': 18000,
        'preferred_location': 'Powai'
    }
]

print("="*60)
print("🏠 ROOMMATE MATCHING ALGORITHM DEMO")
print("="*60)

# Test user (looking for roommate)
test_user = users[0]
print(f"\n👤 Finding matches for: {test_user['name']}")
print(f"   Location: {test_user['preferred_location']}")
print(f"   Budget: ₹{test_user['rent_budget']}")
print(f"   Lifestyle: {test_user['sleep_type']}, {test_user['tidiness']}")

print(f"\n{'='*60}")
print("COMPATIBILITY SCORES:")
print(f"{'='*60}\n")

# Calculate compatibility with all other users
matches = []
for user in users[1:]:
    compatibility = calculate_compatibility(test_user, user)
    matches.append({
        'user': user,
        'score': compatibility
    })

# Sort by compatibility score
matches.sort(key=lambda x: x['score'], reverse=True)

# Display results
for i, match in enumerate(matches, 1):
    user = match['user']
    score = match['score']
    
    status = "🟢 EXCELLENT" if score >= 80 else "🟡 GOOD" if score >= 60 else "🔴 POOR"
    
    print(f"{i}. {user['name']} - {score:.1f}% {status}")
    print(f"   Location: {user['preferred_location']}")
    print(f"   Budget: ₹{user['rent_budget']}")
    print(f"   Lifestyle: {user['sleep_type']}, {user['tidiness']}")
    print(f"   Personality: {user['intro_extro']}, {user['social_activity']} social activity")
    print()

print(f"{'='*60}")
print("✅ MATCHING COMPLETE!")
print(f"{'='*60}")
