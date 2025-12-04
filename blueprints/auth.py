"""
Authentication blueprint
"""
from flask import Blueprint, request, render_template, redirect, url_for, session, jsonify, flash, current_app
from database_service import db_service
from email_service import email_service
from verification_service import verification_service
from utils.auth_decorators import login_required, get_current_user, is_admin
from utils.validators import validate_email, validate_password, validate_student_id, validate_phone, sanitize_string, is_safe_url
from utils.error_handler import safe_route
import secrets

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

def get_bcrypt():
    """Get bcrypt instance"""
    from bcrypt_helper import bcrypt
    return bcrypt

@auth_bp.route('/login', methods=['GET', 'POST'])
@safe_route()
def login():
    """Student login page"""
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        next_url = request.form.get('next') or request.args.get('next', '/')
        
        if not email or not password:
            flash('Email and password are required', 'error')
            return render_template('auth/login.html', email=email)
        
        if not validate_email(email):
            flash('Invalid email format', 'error')
            return render_template('auth/login.html', email=email)
        
        # Get user
        user = db_service.get_user_by_email(email)
        if not user:
            # Same error message to prevent email enumeration
            flash('Invalid email or password', 'error')
            return render_template('auth/login.html', email=email)
        
        # Verify password
        bcrypt = get_bcrypt()
        if not bcrypt.check_password_hash(user.get('password_hash', ''), password):
            flash('Invalid email or password', 'error')
            return render_template('auth/login.html', email=email)
        
        # Set session
        session['user_id'] = user['_id']
        session['email'] = user['email']
        session['role'] = user.get('role', 'student')
        session['username'] = user.get('username', '')
        session['full_name'] = user.get('full_name', '')
        session.permanent = True
        
        # Redirect based on role
        if is_safe_url(next_url):
            return redirect(next_url)
        elif session['role'] == 'student':
            return redirect(url_for('pages.student_profile'))
        elif session['role'] in ['organizer', 'manager']:
            # Organizers and managers go to their dashboard
            return redirect(url_for('pages.organizer_dashboard'))
        elif session['role'] in ['admin', 'staff']:
            return redirect(url_for('pages.admin_dashboard'))
        else:
            return redirect(url_for('pages.landing'))
    
    return render_template('auth/login.html')

@auth_bp.route('/admin/login', methods=['GET', 'POST'])
@safe_route()
def admin_login():
    """Admin login page"""
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        if not email or not password:
            flash('Email and password are required', 'error')
            return render_template('auth/admin_login.html', email=email)
        
        if not validate_email(email):
            flash('Invalid email format', 'error')
            return render_template('auth/admin_login.html', email=email)
        
        # Get user
        user = db_service.get_user_by_email(email)
        if not user:
            flash('Invalid email or password', 'error')
            return render_template('auth/admin_login.html', email=email)
        
        # Check if admin role
        if user.get('role') not in ['admin', 'manager', 'organizer', 'staff']:
            flash('Access denied. Admin login required.', 'error')
            return render_template('auth/admin_login.html', email=email)
        
        # Verify password
        bcrypt = get_bcrypt()
        if not bcrypt.check_password_hash(user.get('password_hash', ''), password):
            flash('Invalid email or password', 'error')
            return render_template('auth/admin_login.html', email=email)
        
        # Set session
        session['user_id'] = user['_id']
        session['email'] = user['email']
        session['role'] = user.get('role', 'admin')
        session['username'] = user.get('username', '')
        session['full_name'] = user.get('full_name', '')
        session.permanent = True
        
        return redirect(url_for('pages.admin_dashboard'))
    
    return render_template('auth/admin_login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
@safe_route()
def register():
    """Student registration page"""
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        student_id = sanitize_string(request.form.get('student_id', ''), 20)
        full_name = sanitize_string(request.form.get('full_name', ''), 100)
        department = sanitize_string(request.form.get('department', ''), 100)
        phone = sanitize_string(request.form.get('phone', ''), 20)
        semester = sanitize_string(request.form.get('semester', ''), 20)
        
        verification_code = request.form.get('verification_code', '').strip()
        
        # Validation - email, password, student_id, and verification_code are required
        if not all([email, password, student_id, verification_code]):
            flash('Email, password, Student ID, and verification code are required', 'error')
            return render_template('auth/student_register.html', 
                                 email=email, student_id=student_id, verification_code=verification_code)
        
        # Verify email verification code
        if not verification_service.verify_code(email, verification_code):
            flash('Invalid or expired verification code. Please request a new code.', 'error')
            return render_template('auth/student_register.html',
                                 email=email, student_id=student_id)
        
        # Fetch student details from student_details collection if not provided
        if not full_name or not department:
            student_details = db_service.db.find_one('student_details', {'student_id': student_id})
            if student_details:
                full_name = full_name or sanitize_string(student_details.get('full_name', ''), 100)
                department = department or sanitize_string(student_details.get('department', ''), 100)
                phone = phone or sanitize_string(student_details.get('phone', ''), 20)
                semester = semester or sanitize_string(student_details.get('semester', ''), 20)
            else:
                flash('Student ID not found in database. Please use Fetch Info button.', 'error')
                return render_template('auth/student_register.html',
                                     email=email, student_id=student_id)
        
        # Validate required fields after fetching
        if not all([full_name, department]):
            flash('Student information is incomplete. Please use Fetch Info button.', 'error')
            return render_template('auth/student_register.html',
                                 email=email, student_id=student_id)
        
        if not validate_email(email):
            flash('Invalid email format', 'error')
            return render_template('auth/student_register.html',
                                 email=email, student_id=student_id)
        
        is_valid, error_msg = validate_password(password)
        if not is_valid:
            flash(error_msg, 'error')
            return render_template('auth/student_register.html',
                                 email=email, student_id=student_id)
        
        if not validate_student_id(student_id):
            flash('Invalid student ID format', 'error')
            return render_template('auth/student_register.html',
                                 email=email, student_id=student_id)
        
        if phone and not validate_phone(phone):
            flash('Invalid phone number format', 'error')
            return render_template('auth/student_register.html',
                                 email=email, student_id=student_id)
        
        # Check if email already exists
        if db_service.get_user_by_email(email):
            flash('Email already registered', 'error')
            return render_template('auth/student_register.html',
                                 email=email, student_id=student_id)
        
        # Check if student_id already exists
        if db_service.get_student_by_id(student_id):
            flash('Student ID already registered', 'error')
            return render_template('auth/student_register.html',
                                 email=email, student_id=student_id)
        
        # Hash password
        bcrypt = get_bcrypt()
        password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        
        # Generate UID
        uid = secrets.token_urlsafe(16)
        
        # Generate username from full_name (first name + last initial)
        username_parts = full_name.split()
        if len(username_parts) > 1:
            username = (username_parts[0] + username_parts[-1][0]).lower()[:50]
        else:
            username = full_name.lower().replace(' ', '')[:50]
        
        # Ensure username is unique
        counter = 1
        original_username = username
        while db_service.db.find_one('users', {'username': username}):
            username = f"{original_username}{counter}"[:50]
            counter += 1
        
        # Create user
        user_data = {
            '_id': uid,
            'email': email,
            'role': 'student',
            'username': username,
            'full_name': full_name,
            'password_hash': password_hash
        }
        db_service.create_user(user_data)
        
        # Create student profile
        student_data = {
            '_id': uid,
            'student_id': student_id,
            'full_name': full_name,
            'username': username,
            'email': email,
            'department': department,
            'phone': phone,
            'semester': semester
        }
        db_service.create_student(student_data)
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/student_register.html')

@auth_bp.route('/logout', methods=['POST'])
@login_required()
def logout():
    """Logout user"""
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('pages.landing'))

@auth_bp.route('/send-verification-code', methods=['POST'])
@safe_route()
def send_verification_code():
    """API: Send email verification code"""
    data = request.get_json()
    email = data.get('email', '').strip().lower() if data else ''
    
    if not email or not validate_email(email):
        return jsonify({'success': False, 'error': 'Invalid email'}), 400
    
    # Generate and store code
    code = verification_service.generate_code()
    verification_service.store_code(email, code)
    
    # Send email
    email_service.send_verification_code(email, code)
    
    return jsonify({'success': True, 'message': 'Verification code sent'})

@auth_bp.route('/verify-email-code', methods=['POST'])
@safe_route()
def verify_email_code():
    """API: Verify email code"""
    data = request.get_json()
    email = data.get('email', '').strip().lower() if data else ''
    code = data.get('code', '') if data else ''
    
    if not email or not code:
        return jsonify({'success': False, 'error': 'Email and code required'}), 400
    
    if verification_service.verify_code(email, code):
        return jsonify({'success': True, 'message': 'Email verified'})
    else:
        return jsonify({'success': False, 'error': 'Invalid or expired code'}), 400

