"""
Authentication system for Medical Prescription Recommendation System
"""

import os
import json
import bcrypt
from flask_login import UserMixin
from datetime import datetime

class User(UserMixin):
    def __init__(self, id, username, email, password_hash, role='doctor'):
        self.id = id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.role = role
        self.created_at = datetime.now().isoformat()

class UserManager:
    def __init__(self, users_file='data/users.json'):
        self.users_file = users_file
        self.users = {}
        self.load_users()
    
    def load_users(self):
        """Load users from JSON file."""
        if os.path.exists(self.users_file):
            try:
                with open(self.users_file, 'r') as f:
                    data = json.load(f)
                    for user_id, user_data in data.items():
                        user = User(
                            id=user_id,
                            username=user_data['username'],
                            email=user_data['email'],
                            password_hash=user_data['password_hash'],
                            role=user_data.get('role', 'doctor')
                        )
                        self.users[user_id] = user
            except Exception as e:
                print(f"Error loading users: {e}")
                self.users = {}
        else:
            # Create default admin user
            self.create_default_admin()
    
    def save_users(self):
        """Save users to JSON file."""
        os.makedirs(os.path.dirname(self.users_file), exist_ok=True)
        data = {}
        for user_id, user in self.users.items():
            data[user_id] = {
                'username': user.username,
                'email': user.email,
                'password_hash': user.password_hash,
                'role': user.role,
                'created_at': user.created_at
            }
        
        with open(self.users_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def create_default_admin(self):
        """Create default admin user."""
        admin_password = self.hash_password('admin123')
        admin_user = User(
            id='1',
            username='admin',
            email='admin@medicalai.com',
            password_hash=admin_password,
            role='admin'
        )
        self.users['1'] = admin_user
        self.save_users()
        print("Default admin user created: username='admin', password='admin123'")
    
    def hash_password(self, password):
        """Hash a password using bcrypt."""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def verify_password(self, password, password_hash):
        """Verify a password against its hash."""
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    
    def create_user(self, username, email, password, role='doctor'):
        """Create a new user."""
        # Check if username or email already exists
        for user in self.users.values():
            if user.username == username:
                return None, "Username already exists"
            if user.email == email:
                return None, "Email already exists"
        
        # Generate new user ID
        user_id = str(len(self.users) + 1)
        
        # Create user
        password_hash = self.hash_password(password)
        user = User(user_id, username, email, password_hash, role)
        self.users[user_id] = user
        self.save_users()
        
        return user, None
    
    def get_user_by_username(self, username):
        """Get user by username."""
        for user in self.users.values():
            if user.username == username:
                return user
        return None
    
    def get_user_by_id(self, user_id):
        """Get user by ID."""
        return self.users.get(user_id)
    
    def authenticate_user(self, username, password):
        """Authenticate a user."""
        user = self.get_user_by_username(username)
        if user and self.verify_password(password, user.password_hash):
            return user
        return None




