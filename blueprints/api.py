"""
API blueprint - async data endpoints
"""
from flask import Blueprint, request, jsonify, session
from database_service import db_service
from utils.auth_decorators import login_required, get_current_user
from utils.error_handler import safe_route
from utils.async_loader import create_async_response, json_response
from datetime import datetime

api_bp = Blueprint('api', __name__, url_prefix='/api')

# ==================== Authentication APIs ====================

@api_bp.route('/auth/login', methods=['POST'])
@safe_route()
def api_login():
    """API: User login"""
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Invalid request'}), 400
    
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    if not email or not password:
        return jsonify({'success': False, 'error': 'Email and password required'}), 400
    
    user = db_service.get_user_by_email(email)
    if not user:
        return jsonify({'success': False, 'error': 'Invalid credentials'}), 401
    
    from bcrypt_helper import bcrypt
    if not bcrypt.check_password_hash(user.get('password_hash', ''), password):
        return jsonify({'success': False, 'error': 'Invalid credentials'}), 401
    
    # Set session
    session['user_id'] = user['_id']
    session['email'] = user['email']
    session['role'] = user.get('role', 'student')
    session['username'] = user.get('username', '')
    session['full_name'] = user.get('full_name', '')
    session.permanent = True
    
    return jsonify({
        'success': True,
        'user': {
            'user_id': user['_id'],
            'email': user['email'],
            'role': user.get('role'),
            'username': user.get('username'),
            'full_name': user.get('full_name')
        }
    })

@api_bp.route('/auth/logout', methods=['POST'])
@login_required()
def api_logout():
    """API: User logout"""
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out'})

@api_bp.route('/auth/current-user', methods=['GET'])
@safe_route()
def api_current_user():
    """API: Get current user"""
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    return jsonify({'success': True, 'user': user})

@api_bp.route('/auth/verify-token', methods=['POST'])
@safe_route()
def api_verify_token():
    """API: Verify session token"""
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'error': 'Invalid token'}), 401
    return jsonify({'success': True, 'user': user})

@api_bp.route('/auth/send-verification-code', methods=['POST'])
@safe_route()
def api_send_verification_code():
    """API: Send email verification code"""
    from utils.validators import validate_email
    from verification_service import verification_service
    from email_service import email_service
    
    data = request.get_json()
    email = data.get('email', '').strip().lower() if data else ''
    
    if not email or not validate_email(email):
        return jsonify({'success': False, 'error': 'Invalid email'}), 400
    
    # Generate and store code
    code = verification_service.generate_code()
    verification_service.store_code(email, code)
    
    # Send email
    success = email_service.send_verification_code(email, code)
    
    if success:
        return jsonify({'success': True, 'message': 'Verification code sent'})
    else:
        return jsonify({'success': False, 'error': 'Failed to send email'}), 500

@api_bp.route('/auth/verify-email-code', methods=['POST'])
@safe_route()
def api_verify_email_code():
    """API: Verify email code"""
    from verification_service import verification_service
    
    data = request.get_json()
    email = data.get('email', '').strip().lower() if data else ''
    code = data.get('code', '') if data else ''
    
    if not email or not code:
        return jsonify({'success': False, 'error': 'Email and code required'}), 400
    
    if verification_service.verify_code(email, code):
        return jsonify({'success': True, 'message': 'Email verified'})
    else:
        return jsonify({'success': False, 'error': 'Invalid or expired code'}), 400

@api_bp.route('/auth/fetch-student-info', methods=['POST'])
@safe_route()
def api_fetch_student_info():
    """API: Fetch student information from student_data collection"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'Invalid request'}), 400
        
        student_id = data.get('student_id', '').strip()
        if not student_id:
            return jsonify({'success': False, 'error': 'Student ID is required'}), 400
        
        # Fetch from student_data collection
        student_data = db_service.db.find_one('student_data', {'student_id': student_id})
        
        if not student_data:
            return jsonify({'success': False, 'error': 'Student not found in database'}), 404
        
        # Return student information with new field names
        return jsonify({
            'success': True,
            'student': {
                'student_id': student_data.get('student_id', ''),
                'student_name': student_data.get('student_name', ''),
                'student_department': student_data.get('student_department', ''),
                'student_semester': student_data.get('student_semester', '')
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== Data APIs ====================

@api_bp.route('/landing/stats', methods=['GET'])
@safe_route()
def api_landing_stats():
    """API: Landing page statistics"""
    try:
        stats = db_service.get_stats()
        return jsonify(create_async_response(stats))
    except Exception as e:
        return jsonify(create_async_response(None, success=False, message=str(e))), 500

@api_bp.route('/admin/dashboard/data', methods=['GET'])
@login_required(roles=['admin', 'manager', 'organizer', 'staff'])
@safe_route()
def api_admin_dashboard_data():
    """API: Admin dashboard data"""
    try:
        from mongodb_service import mongodb_service
        from datetime import datetime, timedelta
        
        # Event stats
        total_events = db_service.db.count('events', {})
        active_events = db_service.count_events_by_status('active')
        completed_events = db_service.count_events_by_status('completed')
        draft_events = db_service.count_events_by_status('draft')
        cancelled_events = db_service.count_events_by_status('cancelled')
        postponed_events = db_service.count_events_by_status('postponed')
        
        # Registration stats
        total_registrations = db_service.db.count('bookings', {})
        pending_registrations = db_service.count_bookings_by_status('pending')
        
        # Student count
        total_students = db_service.db.count('students', {})
        
        # Calculate revenue
        revenue_pipeline = [
            {'$match': {'status': 'confirmed'}},
            {'$group': {'_id': None, 'total': {'$sum': '$revenue'}}}
        ]
        revenue_result = mongodb_service.aggregate('bookings', revenue_pipeline)
        total_revenue = revenue_result[0]['total'] if revenue_result and len(revenue_result) > 0 else 0
        
        # Get registration trend data (last 7 days)
        registration_trend = []
        for i in range(6, -1, -1):
            date = datetime.now() - timedelta(days=i)
            start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
            end_of_day = date.replace(hour=23, minute=59, second=59, microsecond=999999)
            count = db_service.db.count('bookings', {
                'created_at': {
                    '$gte': start_of_day,
                    '$lte': end_of_day
                }
            })
            registration_trend.append(count)
        
        # Get student registration trend (last 6 months)
        student_trend = []
        months_labels = []
        for i in range(5, -1, -1):
            date = datetime.now() - timedelta(days=30 * i)
            start_of_month = date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            if i == 0:
                end_of_month = datetime.now()
            else:
                next_month = start_of_month + timedelta(days=32)
                end_of_month = next_month.replace(day=1) - timedelta(seconds=1)
            
            count = db_service.db.count('students', {
                'created_at': {
                    '$gte': start_of_month,
                    '$lte': end_of_month
                }
            })
            student_trend.append(count)
            months_labels.append(date.strftime('%b'))
        
        # Get recent events
        recent_events = db_service.get_events(limit=5, sort=[('created_at', -1)])
        
        # Get pending bookings
        pending_bookings = db_service.get_bookings(
            query={'status': 'pending'},
            limit=10,
            sort=[('created_at', 1)]
        )
        
        data = {
            'stats': {
                'total_events': total_events,
                'active_events': active_events,
                'completed_events': completed_events,
                'draft_events': draft_events,
                'cancelled_events': cancelled_events,
                'postponed_events': postponed_events,
                'total_registrations': total_registrations,
                'pending_registrations': pending_registrations,
                'total_revenue': total_revenue,
                'total_students': total_students
            },
            'charts': {
                'registration_trend': registration_trend,
                'student_trend': student_trend,
                'student_months': months_labels
            },
            'recent_events': recent_events,
            'pending_bookings': pending_bookings
        }
        
        return jsonify(create_async_response(data))
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify(create_async_response(None, success=False, message=str(e))), 500

@api_bp.route('/admin/financial/data', methods=['GET'])
@login_required(roles=['admin', 'manager'])
@safe_route()
def api_admin_financial_data():
    """API: Admin financial data"""
    try:
        from mongodb_service import mongodb_service
        from datetime import timedelta
        
        # Calculate total revenue
        revenue_pipeline = [
            {'$match': {'status': 'confirmed'}},
            {'$group': {'_id': None, 'total': {'$sum': '$revenue'}}}
        ]
        revenue_result = mongodb_service.aggregate('bookings', revenue_pipeline)
        total_revenue = revenue_result[0]['total'] if revenue_result and len(revenue_result) > 0 else 0
        
        # Total registrations
        total_registrations = db_service.db.count('bookings', {})
        
        # Weekly revenue (last 7 days)
        revenue_weekly = []
        revenue_weekly_labels = []
        for i in range(6, -1, -1):
            date = datetime.now() - timedelta(days=i)
            start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
            end_of_day = date.replace(hour=23, minute=59, second=59, microsecond=999999)
            
            revenue_pipeline = [
                {
                    '$match': {
                        'status': 'confirmed',
                        'created_at': {
                            '$gte': start_of_day,
                            '$lte': end_of_day
                        }
                    }
                },
                {'$group': {'_id': None, 'total': {'$sum': '$revenue'}}}
            ]
            revenue_result = mongodb_service.aggregate('bookings', revenue_pipeline)
            daily_revenue = revenue_result[0]['total'] if revenue_result and len(revenue_result) > 0 else 0
            revenue_weekly.append(daily_revenue)
            revenue_weekly_labels.append(date.strftime('%a'))
        
        # Monthly revenue (last 6 months)
        revenue_monthly = []
        revenue_monthly_labels = []
        for i in range(5, -1, -1):
            date = datetime.now() - timedelta(days=30 * i)
            start_of_month = date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            if i == 0:
                end_of_month = datetime.now()
            else:
                next_month = start_of_month + timedelta(days=32)
                end_of_month = next_month.replace(day=1) - timedelta(seconds=1)
            
            revenue_pipeline = [
                {
                    '$match': {
                        'status': 'confirmed',
                        'created_at': {
                            '$gte': start_of_month,
                            '$lte': end_of_month
                        }
                    }
                },
                {'$group': {'_id': None, 'total': {'$sum': '$revenue'}}}
            ]
            revenue_result = mongodb_service.aggregate('bookings', revenue_pipeline)
            monthly_revenue = revenue_result[0]['total'] if revenue_result and len(revenue_result) > 0 else 0
            revenue_monthly.append(monthly_revenue)
            revenue_monthly_labels.append(date.strftime('%b'))
        
        # Weekly registrations (last 7 days)
        registrations_weekly = []
        registrations_weekly_labels = []
        for i in range(6, -1, -1):
            date = datetime.now() - timedelta(days=i)
            start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
            end_of_day = date.replace(hour=23, minute=59, second=59, microsecond=999999)
            count = db_service.db.count('bookings', {
                'created_at': {
                    '$gte': start_of_day,
                    '$lte': end_of_day
                }
            })
            registrations_weekly.append(count)
            registrations_weekly_labels.append(date.strftime('%a'))
        
        # Monthly registrations (last 6 months)
        registrations_monthly = []
        registrations_monthly_labels = []
        for i in range(5, -1, -1):
            date = datetime.now() - timedelta(days=30 * i)
            start_of_month = date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            if i == 0:
                end_of_month = datetime.now()
            else:
                next_month = start_of_month + timedelta(days=32)
                end_of_month = next_month.replace(day=1) - timedelta(seconds=1)
            
            count = db_service.db.count('bookings', {
                'created_at': {
                    '$gte': start_of_month,
                    '$lte': end_of_month
                }
            })
            registrations_monthly.append(count)
            registrations_monthly_labels.append(date.strftime('%b'))
        
        data = {
            'stats': {
                'total_revenue': total_revenue,
                'total_registrations': total_registrations
            },
            'charts': {
                'revenue_weekly': revenue_weekly,
                'revenue_weekly_labels': revenue_weekly_labels,
                'revenue_monthly': revenue_monthly,
                'revenue_monthly_labels': revenue_monthly_labels,
                'registrations_weekly': registrations_weekly,
                'registrations_weekly_labels': registrations_weekly_labels,
                'registrations_monthly': registrations_monthly,
                'registrations_monthly_labels': registrations_monthly_labels
            }
        }
        
        return jsonify(create_async_response(data))
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify(create_async_response(None, success=False, message=str(e))), 500

@api_bp.route('/student/profile/data', methods=['GET'])
@login_required(roles=['student'])
@safe_route()
def api_student_profile_data():
    """API: Student profile data"""
    try:
        user_id = session['user_id']
        
        # Get registration stats
        total_registrations = db_service.db.count('bookings', {'user_id': user_id})
        upcoming_registrations = db_service.db.count('bookings', {
            'user_id': user_id,
            'status': 'confirmed'
        })
        completed_registrations = db_service.db.count('bookings', {
            'user_id': user_id,
            'status': 'confirmed'
        })
        
        # Get recent registrations
        recent_bookings = db_service.get_bookings(
            query={'user_id': user_id},
            limit=5,
            sort=[('created_at', -1)]
        )
        
        # Get upcoming event
        upcoming_booking = None
        bookings = db_service.get_bookings(
            query={'user_id': user_id, 'status': 'confirmed'},
            limit=1,
            sort=[('created_at', 1)]
        )
        if bookings:
            upcoming_booking = bookings[0]
            event = db_service.get_event(upcoming_booking.get('event_id', ''))
            upcoming_booking['event'] = event
        
        # Get last activity
        last_booking = db_service.get_bookings(
            query={'user_id': user_id},
            limit=1,
            sort=[('created_at', -1)]
        )
        last_activity = last_booking[0].get('created_at') if last_booking else None
        
        data = {
            'stats': {
                'total_registrations': total_registrations,
                'upcoming_registrations': upcoming_registrations,
                'completed_registrations': completed_registrations
            },
            'recent_registrations': recent_bookings,
            'upcoming_event': upcoming_booking,
            'last_activity': last_activity
        }
        
        return jsonify(create_async_response(data))
    except Exception as e:
        return jsonify(create_async_response(None, success=False, message=str(e))), 500

@api_bp.route('/feedback', methods=['POST'])
@safe_route()
def api_feedback():
    """API: Submit feedback"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'Invalid request'}), 400
        
        event_id = data.get('event_id', '').strip()
        author = data.get('author', '').strip()
        score = float(data.get('score', 0))
        comment = data.get('comment', '').strip()
        role = data.get('role', 'guest')
        user_id = session.get('user_id')
        
        if not event_id or not author or score < 1 or score > 5:
            return jsonify({'success': False, 'error': 'Invalid data'}), 400
        
        import secrets
        feedback_data = {
            '_id': secrets.token_urlsafe(16),
            'event_id': event_id,
            'user_id': user_id,
            'author': author,
            'score': score,
            'comment': comment,
            'role': role,
            'submitted_at': datetime.utcnow().isoformat()
        }
        
        db_service.create_feedback(feedback_data)
        
        return jsonify({'success': True, 'message': 'Feedback submitted'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/event/<event_id>', methods=['GET'])
@safe_route()
def api_get_event(event_id):
    """API: Get event by ID"""
    try:
        event = db_service.get_event(event_id)
        if not event:
            return jsonify({'success': False, 'error': 'Event not found'}), 404
        return jsonify({'success': True, 'event': event})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/predict-crowd', methods=['POST'])
@safe_route()
def api_predict_crowd():
    """API: Predict crowd attendance using ML model"""
    try:
        from predict_crowd import predict_crowd
        
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Invalid request'}), 400
        
        # Extract and validate input fields
        holiday = data.get('holiday')
        weather = data.get('weather', '').strip()
        location_capacity = data.get('location_capacity')
        registrations = data.get('registrations')
        ticket_price = data.get('ticket_price')
        day_of_week = data.get('day_of_week')
        month = data.get('month')
        event_type = data.get('event_type', '').strip()
        
        # Validate required fields
        if holiday is None or weather is None or location_capacity is None or \
           registrations is None or ticket_price is None or day_of_week is None or \
           month is None or not event_type:
            return jsonify({'error': 'All fields are required'}), 400
        
        # Convert to appropriate types
        try:
            holiday = int(holiday)
            location_capacity = int(location_capacity)
            registrations = int(registrations)
            ticket_price = float(ticket_price)
            day_of_week = int(day_of_week)
            month = int(month)
        except (ValueError, TypeError) as e:
            return jsonify({'error': f'Invalid numeric value: {str(e)}'}), 400
        
        # Make prediction using helper function
        predicted_attendance = predict_crowd(
            holiday=holiday,
            weather=weather,
            location_capacity=location_capacity,
            registrations=registrations,
            ticket_price=ticket_price,
            day_of_week=day_of_week,
            month=month,
            event_type=event_type
        )
        
        return jsonify({'predicted_attendance': predicted_attendance})
    
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

def _parse_event_date(date_value):
    """Helper function to parse event date from various formats"""
    from datetime import datetime
    
    if date_value is None:
        return datetime.now()
    
    # If already a datetime object
    if isinstance(date_value, datetime):
        return date_value
    
    # If string, try to parse
    if isinstance(date_value, str):
        # Try ISO format
        try:
            # Handle Z suffix
            date_str = date_value.replace('Z', '+00:00')
            return datetime.fromisoformat(date_str)
        except:
            pass
        
        # Try common formats
        formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%d',
            '%d/%m/%Y',
            '%m/%d/%Y'
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_value, fmt)
            except:
                continue
    
    # Fallback to current time
    return datetime.now()

@api_bp.route('/event/<event_id>/prediction', methods=['GET'])
@safe_route()
def api_event_prediction(event_id):
    """API: Get prediction and risk level for an event"""
    try:
        from ml.predictor import predict_attendance
        
        # Load event from DB
        event = db_service.get_event(event_id)
        if not event:
            return jsonify({'success': False, 'error': 'Event not found'}), 404
        
        # Extract features from event
        start_date = _parse_event_date(event.get('start_date'))
        
        # Calculate day of week (1=Monday, 7=Sunday)
        day_of_week = start_date.isoweekday()
        
        # Calculate month (1-12)
        month = start_date.month
        
        # Determine if holiday (simplified - can be enhanced)
        # Check if it's a weekend (Saturday=6, Sunday=7)
        holiday = 1 if day_of_week >= 6 else 0
        
        # Get weather (with fallback)
        weather = (event.get('weather') or 'sunny').lower()
        
        # Get capacity (with fallback)
        capacity = event.get('capacity') or 100
        
        # Get registrations (with fallback)
        registrations = event.get('registered') or 0
        
        # Get ticket price (with fallback)
        ticket_price = event.get('price') or 0
        
        # Get event type (with fallback to 'seminar' as a common type)
        event_type = (event.get('event_type') or 'seminar').lower()
        
        # Handle capacity = 0 edge case
        if capacity == 0:
            capacity = 100  # Default fallback
        
        # Make prediction
        try:
            predicted = predict_attendance(
                holiday=holiday,
                weather=weather,
                location_capacity=capacity,
                registrations=registrations,
                ticket_price=ticket_price,
                day_of_week=day_of_week,
                month=month,
                event_type=event_type
            )
        except Exception as pred_error:
            return jsonify({
                'success': False,
                'error': f'Prediction failed: {str(pred_error)}'
            }), 500
        
        # Calculate risk level based on ratio
        ratio = predicted / capacity if capacity > 0 else 0
        
        if ratio < 0.4:
            risk = 'low'
        elif ratio < 0.7:
            risk = 'medium'
        elif ratio <= 1.0:
            risk = 'high'
        else:
            risk = 'overbooked'
        
        return jsonify({
            'success': True,
            'prediction': int(predicted),
            'capacity': int(capacity),
            'registrations': int(registrations),
            'risk': risk,
            'ratio': round(ratio, 2)
        })
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/event/<event_id>/graph', methods=['GET'])
@safe_route()
def api_event_graph(event_id):
    """API: Generate and return bar chart comparing capacity, registrations, and prediction"""
    try:
        from flask import send_file
        from ml.predictor import predict_attendance
        from datetime import datetime
        import matplotlib
        matplotlib.use('Agg')  # Use PNG backend
        import matplotlib.pyplot as plt
        import io
        
        # Load event from DB
        event = db_service.get_event(event_id)
        if not event:
            return jsonify({'success': False, 'error': 'Event not found'}), 404
        
        # Extract features from event (same as prediction endpoint)
        start_date = _parse_event_date(event.get('start_date'))
        
        day_of_week = start_date.isoweekday()
        month = start_date.month
        holiday = 1 if day_of_week >= 6 else 0
        weather = (event.get('weather') or 'sunny').lower()
        capacity = event.get('capacity') or 100
        registrations = event.get('registered') or 0
        ticket_price = event.get('price') or 0
        event_type = (event.get('event_type') or 'general').lower()
        
        if capacity == 0:
            capacity = 100
        
        # Make prediction
        predicted = predict_attendance(
            holiday=holiday,
            weather=weather,
            location_capacity=capacity,
            registrations=registrations,
            ticket_price=ticket_price,
            day_of_week=day_of_week,
            month=month,
            event_type=event_type
        )
        
        # Create bar chart
        fig, ax = plt.subplots(figsize=(8, 6))
        
        categories = ['Capacity', 'Registrations', 'Predicted']
        values = [capacity, registrations, predicted]
        colors = ['#6366f1', '#10b981', '#f59e0b']
        
        bars = ax.bar(categories, values, color=colors, alpha=0.8)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom', fontsize=12, fontweight='bold')
        
        # Set labels and title
        ax.set_ylabel('Attendance', fontsize=12, fontweight='bold')
        ax.set_title(f'{event.get("title", "Event")} - Attendance Comparison', 
                    fontsize=14, fontweight='bold', pad=20)
        
        # Remove top and right spines
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        # Grid
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)
        
        # Adjust layout
        plt.tight_layout()
        
        # Save to bytes buffer
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', dpi=100, bbox_inches='tight')
        img_buffer.seek(0)
        plt.close()
        
        return send_file(img_buffer, mimetype='image/png')
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

def _format_date_for_csv(date_value):
    """Helper function to format date for CSV export"""
    if date_value is None:
        return 'N/A'
    
    date_obj = _parse_event_date(date_value)
    return date_obj.strftime('%Y-%m-%d %H:%M:%S')

def _get_day_name(day_of_week):
    """Get day name from day of week number (1=Monday, 7=Sunday)"""
    days = {
        1: 'Monday',
        2: 'Tuesday',
        3: 'Wednesday',
        4: 'Thursday',
        5: 'Friday',
        6: 'Saturday',
        7: 'Sunday'
    }
    return days.get(day_of_week, 'Unknown')

def _get_month_name(month):
    """Get month name from month number (1-12)"""
    months = {
        1: 'January', 2: 'February', 3: 'March', 4: 'April',
        5: 'May', 6: 'June', 7: 'July', 8: 'August',
        9: 'September', 10: 'October', 11: 'November', 12: 'December'
    }
    return months.get(month, 'Unknown')

@api_bp.route('/event/<event_id>/export/event', methods=['GET'])
@safe_route()
def api_export_event_data(event_id):
    """API: Export event data as CSV"""
    try:
        from flask import Response
        from datetime import datetime
        import csv
        import io
        
        # Load event from DB
        event = db_service.get_event(event_id)
        if not event:
            return jsonify({'success': False, 'error': 'Event not found'}), 404
        
        # Create CSV in memory
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write headers
        writer.writerow(['Field', 'Value'])
        
        # Write event data
        writer.writerow(['Event ID', event.get('_id', 'N/A')])
        writer.writerow(['Title', event.get('title', 'N/A')])
        writer.writerow(['Description', event.get('description', 'N/A')])
        writer.writerow(['Event Type', event.get('event_type', 'N/A')])
        writer.writerow(['Start Date', _format_date_for_csv(event.get('start_date'))])
        writer.writerow(['End Date', _format_date_for_csv(event.get('end_date'))])
        writer.writerow(['Location', event.get('location', 'N/A')])
        writer.writerow(['Capacity', event.get('capacity', 'N/A')])
        writer.writerow(['Registered', event.get('registered', 0)])
        writer.writerow(['Available Spots', (event.get('capacity', 0) or 0) - (event.get('registered', 0) or 0)])
        writer.writerow(['Price', event.get('price', 0)])
        writer.writerow(['Revenue', event.get('revenue', 0)])
        writer.writerow(['Status', event.get('status', 'N/A')])
        writer.writerow(['Weather', event.get('weather', 'N/A')])
        writer.writerow(['Image URL', event.get('image_url', 'N/A')])
        writer.writerow(['Organizer ID', event.get('organizer_id', 'Not assigned')])
        writer.writerow(['Created At', _format_date_for_csv(event.get('created_at'))])
        writer.writerow(['Updated At', _format_date_for_csv(event.get('updated_at'))])
        
        # Get CSV string
        csv_string = output.getvalue()
        output.close()
        
        # Create response with CSV
        response = Response(
            csv_string,
            mimetype='text/csv',
            headers={
                'Content-Disposition': f'attachment; filename=event_{event_id}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            }
        )
        
        return response
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/event/<event_id>/export/prediction', methods=['GET'])
@safe_route()
def api_export_prediction_data(event_id):
    """API: Export crowd prediction data as CSV"""
    try:
        from flask import Response
        from ml.predictor import predict_attendance
        from datetime import datetime
        import csv
        import io
        
        # Load event from DB
        event = db_service.get_event(event_id)
        if not event:
            return jsonify({'success': False, 'error': 'Event not found'}), 404
        
        # Extract features from event (same as prediction endpoint)
        start_date = _parse_event_date(event.get('start_date'))
        day_of_week = start_date.isoweekday()
        month = start_date.month
        holiday = 1 if day_of_week >= 6 else 0
        weather = (event.get('weather') or 'sunny').lower()
        capacity = event.get('capacity') or 100
        registrations = event.get('registered', 0)
        ticket_price = event.get('price') or 0
        event_type = (event.get('event_type') or 'seminar').lower()
        
        if capacity == 0:
            capacity = 100
        
        # Make prediction
        try:
            predicted = predict_attendance(
                holiday=holiday,
                weather=weather,
                location_capacity=capacity,
                registrations=registrations,
                ticket_price=ticket_price,
                day_of_week=day_of_week,
                month=month,
                event_type=event_type
            )
        except Exception as pred_error:
            return jsonify({
                'success': False,
                'error': f'Prediction failed: {str(pred_error)}'
            }), 500
        
        # Calculate risk level and ratio
        ratio = predicted / capacity if capacity > 0 else 0
        
        if ratio < 0.4:
            risk = 'low'
        elif ratio < 0.7:
            risk = 'medium'
        elif ratio <= 1.0:
            risk = 'high'
        else:
            risk = 'overbooked'
        
        # Create CSV in memory
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write headers
        writer.writerow(['Field', 'Value'])
        
        # Write prediction data
        writer.writerow(['Event ID', event.get('_id', 'N/A')])
        writer.writerow(['Event Title', event.get('title', 'N/A')])
        writer.writerow(['Event Date', _format_date_for_csv(event.get('start_date'))])
        writer.writerow(['', ''])  # Empty row for spacing
        writer.writerow(['Prediction Features', ''])
        writer.writerow(['Holiday', 'Yes' if holiday else 'No'])
        writer.writerow(['Weather', weather.title()])
        writer.writerow(['Location Capacity', capacity])
        writer.writerow(['Current Registrations', registrations])
        writer.writerow(['Ticket Price', ticket_price])
        writer.writerow(['Day of Week', _get_day_name(day_of_week)])
        writer.writerow(['Month', _get_month_name(month)])
        writer.writerow(['Event Type', event_type.replace('_', ' ').title()])
        writer.writerow(['', ''])  # Empty row for spacing
        writer.writerow(['Prediction Results', ''])
        writer.writerow(['Predicted Attendance', predicted])
        writer.writerow(['Capacity', capacity])
        writer.writerow(['Current Registrations', registrations])
        writer.writerow(['Predicted Ratio', f'{ratio:.2%}'])
        writer.writerow(['Risk Level', risk.upper()])
        writer.writerow(['Capacity Utilization', f'{ratio:.2%}'])
        writer.writerow(['Over/Under Capacity', f'{predicted - capacity}' if predicted != capacity else '0'])
        writer.writerow(['', ''])  # Empty row for spacing
        writer.writerow(['Export Date', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
        
        # Get CSV string
        csv_string = output.getvalue()
        output.close()
        
        # Create response with CSV
        response = Response(
            csv_string,
            mimetype='text/csv',
            headers={
                'Content-Disposition': f'attachment; filename=prediction_{event_id}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            }
        )
        
        return response
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

