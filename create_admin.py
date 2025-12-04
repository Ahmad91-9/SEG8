"""
Script to create an admin user for Ventixe Event Management System
Run this script to create an admin account that you can use to log in.
"""
import sys
from database_service import db_service
from bcrypt_helper import bcrypt
import secrets

def create_admin():
    """Create an admin user"""
    
    # Admin account details
    email = input("Enter admin email (e.g., admin@ventixe.com): ").strip().lower()
    password = input("Enter admin password (min 6 characters): ").strip()
    full_name = input("Enter admin full name: ").strip()
    username = input("Enter admin username: ").strip()
    
    if not all([email, password, full_name, username]):
        print("Error: All fields are required!")
        return False
    
    if len(password) < 6:
        print("Error: Password must be at least 6 characters!")
        return False
    
    # Check if email already exists
    existing_user = db_service.get_user_by_email(email)
    if existing_user:
        print(f"Error: User with email {email} already exists!")
        return False
    
    # Hash password
    password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    # Generate unique ID
    uid = secrets.token_urlsafe(16)
    
    # Create user with admin role
    user_data = {
        '_id': uid,
        'email': email,
        'role': 'admin',  # This makes it an admin account
        'username': username,
        'full_name': full_name,
        'password_hash': password_hash
    }
    
    try:
        db_service.create_user(user_data)
        print(f"\n✅ Admin account created successfully!")
        print(f"Email: {email}")
        print(f"Role: admin")
        print(f"\nYou can now log in at: http://localhost:5000/auth/admin/login")
        return True
    except Exception as e:
        print(f"Error creating admin account: {str(e)}")
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("Ventixe Event Management System - Admin Account Creator")
    print("=" * 60)
    print()
    
    try:
        create_admin()
    except KeyboardInterrupt:
        print("\n\nCancelled.")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {str(e)}")
        sys.exit(1)

