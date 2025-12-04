"""
Pages blueprint - all page routes
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from database_service import db_service
from utils.auth_decorators import login_required, get_current_user, is_student, is_admin
from utils.error_handler import safe_route
from utils.pagination import paginate
from utils.validators import sanitize_string
import qrcode
import io
import base64

pages_bp = Blueprint('pages', __name__)

# ==================== Public Pages ====================

@pages_bp.route('/')
@safe_route()
def landing():
    """Landing page"""
    # Get featured events (4 most recent active events)
    events = db_service.get_events(
        query={'status': 'active'},
        limit=4,
        sort=[('start_date', 1)]
    )
    return render_template('pages/landing/index.html', featured_events=events)

@pages_bp.route('/events')
@safe_route()
def events_grid():
    """Events grid view"""
    page = int(request.args.get('page', 1))
    category = request.args.get('category', '')
    search = request.args.get('search', '').strip()
    
    query = {'status': {'$ne': 'draft'}}
    if category:
        query['category'] = category
    
    if search:
        query['$or'] = [
            {'title': {'$regex': search, '$options': 'i'}},
            {'description': {'$regex': search, '$options': 'i'}}
        ]
    
    all_events = db_service.get_events(query=query, limit=1000)
    paginated = paginate(all_events, page, per_page=12)
    
    # Get unique categories
    categories = set()
    for event in all_events:
        if event.get('category'):
            categories.add(event['category'])
    
    return render_template('pages/events_grid/index.html', 
                         events=paginated['items'],
                         pagination=paginated,
                         categories=sorted(categories),
                         current_category=category,
                         search_query=search)

@pages_bp.route('/events/list')
@safe_route()
def events_list():
    """Events list view"""
    page = int(request.args.get('page', 1))
    status_filter = request.args.get('status', '')
    sort_by = request.args.get('sort', 'start_date')
    
    query = {}
    if status_filter:
        query['status'] = status_filter
    
    sort_order = 1 if sort_by == 'start_date' else -1
    sort_list = [(sort_by, sort_order)]
    
    all_events = db_service.get_events(query=query, limit=1000, sort=sort_list)
    paginated = paginate(all_events, page, per_page=20)
    
    return render_template('pages/events_list/index.html',
                         events=paginated['items'],
                         pagination=paginated,
                         status_filter=status_filter,
                         sort_by=sort_by)

@pages_bp.route('/events/<event_id>')
@safe_route()
def event_details(event_id):
    """Event details page"""
    event = db_service.get_event(event_id)
    if not event:
        flash('Event not found', 'error')
        return redirect(url_for('pages.events_grid'))
    
    # Check if user is registered
    is_registered = False
    booking = None
    if 'user_id' in session:
        booking = db_service.get_user_booking_for_event(session['user_id'], event_id)
        is_registered = booking is not None
    
    return render_template('pages/event_details/index.html',
                         event=event,
                         is_registered=is_registered,
                         booking=booking)

@pages_bp.route('/gallery')
@safe_route()
def gallery():
    """Gallery page"""
    # Get events with images
    events = db_service.get_events(query={'image_url': {'$exists': True, '$ne': ''}}, limit=50)
    return render_template('pages/gallery/index.html', events=events)

@pages_bp.route('/feedback', methods=['GET', 'POST'])
@safe_route()
def feedback_form():
    """Public feedback form"""
    if request.method == 'POST':
        event_id = request.form.get('event_id', '').strip()
        author = sanitize_string(request.form.get('author', ''), 100)
        score = float(request.form.get('score', 0))
        comment = sanitize_string(request.form.get('comment', ''), 1000)
        role = sanitize_string(request.form.get('role', 'guest'), 50)
        
        if not event_id or not author or score < 1 or score > 5:
            flash('Please fill all required fields correctly', 'error')
            return render_template('pages/feedback_form/index.html')
        
        # Create feedback
        import secrets
        feedback_data = {
            '_id': secrets.token_urlsafe(16),
            'event_id': event_id,
            'user_id': None,  # Public feedback
            'author': author,
            'score': score,
            'comment': comment,
            'role': role
        }
        db_service.create_feedback(feedback_data)
        
        flash('Thank you for your feedback!', 'success')
        return redirect(url_for('pages.feedback_form'))
    
    # Get events for dropdown
    events = db_service.get_events(query={'status': {'$in': ['active', 'completed']}}, limit=100)
    return render_template('pages/feedback_form/index.html', events=events)

# ==================== Student Portal ====================

@pages_bp.route('/student/profile')
@login_required(roles=['student'])
@safe_route()
def student_profile():
    """Student profile page"""
    user_id = session['user_id']
    student = db_service.get_student_by_uid(user_id)
    
    if not student:
        flash('Student profile not found', 'error')
        return redirect(url_for('pages.landing'))
    
    # Get registration stats (will be loaded via AJAX)
    return render_template('pages/student/profile/index.html', student=student)

@pages_bp.route('/student/bookings')
@login_required(roles=['student'])
@safe_route()
def student_bookings():
    """Student bookings page"""
    user_id = session['user_id']
    page = int(request.args.get('page', 1))
    status_filter = request.args.get('status', '')
    
    query = {'user_id': user_id}
    if status_filter:
        query['status'] = status_filter
    
    all_bookings = db_service.get_bookings(query=query, limit=1000)
    
    # Enrich with event data
    for booking in all_bookings:
        event = db_service.get_event(booking.get('event_id', ''))
        booking['event'] = event
    
    paginated = paginate(all_bookings, page, per_page=10)
    
    return render_template('pages/student/bookings/index.html',
                         bookings=paginated['items'],
                         pagination=paginated,
                         status_filter=status_filter)

@pages_bp.route('/student/tickets')
@login_required(roles=['student'])
@safe_route()
def student_tickets():
    """Student tickets page"""
    user_id = session['user_id']
    tickets = db_service.get_tickets_by_user(user_id)
    
    # Enrich with event and booking data
    for ticket in tickets:
        event = db_service.get_event(ticket.get('event_id', ''))
        booking = db_service.get_booking(ticket.get('booking_id', ''))
        ticket['event'] = event
        ticket['booking'] = booking
        
        # Generate QR code if not exists
        if not ticket.get('qr_payload'):
            qr_data = f"{ticket['ticket_code']}|{ticket['event_id']}|{user_id}"
            ticket['qr_payload'] = qr_data
    
    return render_template('pages/student/tickets/index.html', tickets=tickets)

@pages_bp.route('/student/feedback')
@login_required(roles=['student'])
@safe_route()
def student_feedback():
    """Student feedback page"""
    if request.method == 'POST':
        event_id = request.form.get('event_id', '').strip()
        score = float(request.form.get('score', 0))
        comment = sanitize_string(request.form.get('comment', ''), 1000)
        
        if not event_id or score < 1 or score > 5:
            flash('Please fill all required fields correctly', 'error')
            return redirect(url_for('pages.student_feedback'))
        
        user_id = session['user_id']
        user = get_current_user()
        
        import secrets
        feedback_data = {
            '_id': secrets.token_urlsafe(16),
            'event_id': event_id,
            'user_id': user_id,
            'author': user.get('full_name', user.get('username', 'Student')),
            'score': score,
            'comment': comment,
            'role': 'student'
        }
        db_service.create_feedback(feedback_data)
        
        flash('Thank you for your feedback!', 'success')
        return redirect(url_for('pages.student_feedback'))
    
    # Get user's completed events
    user_id = session['user_id']
    bookings = db_service.get_bookings(query={'user_id': user_id, 'status': 'confirmed'}, limit=100)
    
    # Get events
    completed_events = []
    for booking in bookings:
        event = db_service.get_event(booking.get('event_id', ''))
        if event and event.get('status') == 'completed':
            completed_events.append(event)
    
    return render_template('pages/student/feedback/index.html', events=completed_events)

# ==================== Admin Pages ====================

@pages_bp.route('/admin/dashboard')
@login_required(roles=['admin', 'manager', 'organizer', 'staff'])
@safe_route()
def admin_dashboard():
    """Admin dashboard"""
    # Stats will be loaded via AJAX
    return render_template('pages/admin/dashboard/index.html')

@pages_bp.route('/admin/events/manage', methods=['GET', 'POST'])
@login_required(roles=['admin', 'manager', 'organizer'])
@safe_route()
def admin_events_manage():
    """Event management page"""
    if request.method == 'POST':
        # Handle event creation/update
        event_id = request.form.get('event_id', '').strip()
        title = sanitize_string(request.form.get('title', ''), 200)
        description = sanitize_string(request.form.get('description', ''), 5000)
        event_type = sanitize_string(request.form.get('event_type', ''), 100).lower()
        start_date = request.form.get('start_date', '')
        end_date = request.form.get('end_date', '')
        location = sanitize_string(request.form.get('location', ''), 200)
        capacity = int(request.form.get('capacity', 0) or 0)
        price = float(request.form.get('price', 0) or 0)
        status = sanitize_string(request.form.get('status', 'draft'), 50)
        weather = sanitize_string(request.form.get('weather', 'sunny'), 50).lower()
        image_url = request.form.get('image_url', '').strip()
        
        if event_id:
            # Update existing event - preserve registered count, revenue, and organizer_id
            existing_event = db_service.get_event(event_id)
            event_data = {
                'title': title,
                'description': description,
                'event_type': event_type,
                'start_date': start_date,
                'end_date': end_date,
                'location': location,
                'capacity': capacity,
                'registered': existing_event.get('registered', 0) if existing_event else 0,
                'price': price,
                'status': status,
                'weather': weather,
                'image_url': image_url,
                'revenue': existing_event.get('revenue', 0) if existing_event else 0
            }
            # Preserve organizer_id if it exists
            if existing_event and existing_event.get('organizer_id'):
                event_data['organizer_id'] = existing_event.get('organizer_id')
            db_service.update_event(event_id, event_data)
            flash('Event updated successfully', 'success')
        else:
            # Create new event
            event_data = {
                'title': title,
                'description': description,
                'event_type': event_type,
                'start_date': start_date,
                'end_date': end_date,
                'location': location,
                'capacity': capacity,
                'registered': 0,
                'price': price,
                'status': status,
                'weather': weather,
                'image_url': image_url,
                'revenue': 0
            }
            import secrets
            event_data['_id'] = secrets.token_urlsafe(16)
            db_service.create_event(event_data)
            flash('Event created successfully', 'success')
        
        return redirect(url_for('pages.admin_events_manage'))
    
    # Handle GET requests with query parameters
    edit_id = request.args.get('edit', '').strip()
    delete_id = request.args.get('delete', '').strip()
    
    # Handle delete action
    if delete_id:
        db_service.delete_event(delete_id)
        flash('Event deleted successfully', 'success')
        return redirect(url_for('pages.admin_events_manage'))
    
    # Get event to edit if edit_id is provided
    event_to_edit = None
    if edit_id:
        event_to_edit = db_service.get_event(edit_id)
    
    # Get all events
    events = db_service.get_events(limit=1000, sort=[('start_date', -1)])
    
    # Enrich events with organizer information
    from mongodb_service import mongodb_service
    for event in events:
        organizer_id = event.get('organizer_id')
        if organizer_id:
            organizer = mongodb_service.find_one('users', {'_id': organizer_id})
            if organizer:
                event['organizer_name'] = organizer.get('full_name', organizer.get('username', 'Unknown'))
            else:
                event['organizer_name'] = None
        else:
            event['organizer_name'] = None
    
    return render_template('pages/admin/events_form/index.html', 
                         events=events, 
                         event_to_edit=event_to_edit)

@pages_bp.route('/admin/bookings')
@login_required(roles=['admin', 'manager', 'organizer', 'staff'])
@safe_route()
def admin_bookings():
    """Bookings management page"""
    page = int(request.args.get('page', 1))
    event_filter = request.args.get('event', '')
    status_filter = request.args.get('status', '')
    
    query = {}
    if event_filter:
        query['event_id'] = event_filter
    if status_filter:
        query['status'] = status_filter
    
    all_bookings = db_service.get_bookings(query=query, limit=1000)
    
    # Enrich with event data
    for booking in all_bookings:
        event = db_service.get_event(booking.get('event_id', ''))
        booking['event'] = event
    
    paginated = paginate(all_bookings, page, per_page=20)
    
    # Get events for filter
    events = db_service.get_events(limit=1000)
    
    return render_template('pages/admin/bookings/index.html',
                         bookings=paginated['items'],
                         pagination=paginated,
                         events=events,
                         event_filter=event_filter,
                         status_filter=status_filter)

@pages_bp.route('/admin/tickets')
@login_required(roles=['admin', 'manager', 'organizer', 'staff'])
@safe_route()
def admin_tickets():
    """Ticket generator page"""
    return render_template('pages/admin/ticket_generator/index.html')

@pages_bp.route('/admin/calendar')
@login_required(roles=['admin', 'manager', 'organizer', 'staff'])
@safe_route()
def admin_calendar():
    """Calendar view page"""
    events = db_service.get_events(limit=1000)
    return render_template('pages/admin/calendar/index.html', events=events)

@pages_bp.route('/admin/invoices')
@login_required(roles=['admin', 'manager', 'organizer', 'staff'])
@safe_route()
def admin_invoices():
    """Invoices page"""
    from mongodb_service import mongodb_service
    invoices = mongodb_service.find_many('invoices', limit=1000, sort=[('created_at', -1)])
    return render_template('pages/admin/invoices/index.html', invoices=invoices)

@pages_bp.route('/admin/inbox')
@login_required(roles=['admin', 'manager', 'organizer', 'staff'])
@safe_route()
def admin_inbox():
    """Inbox page"""
    from mongodb_service import mongodb_service
    messages = mongodb_service.find_many('messages', limit=1000, sort=[('created_at', -1)])
    return render_template('pages/admin/inbox/index.html', messages=messages)

@pages_bp.route('/admin/gallery')
@login_required(roles=['admin', 'manager', 'organizer'])
@safe_route()
def admin_gallery():
    """Gallery manager page"""
    events = db_service.get_events(query={'image_url': {'$exists': True, '$ne': ''}}, limit=1000)
    return render_template('pages/admin/gallery_manager/index.html', events=events)

@pages_bp.route('/admin/financial')
@login_required(roles=['admin', 'manager'])
@safe_route()
def admin_financial():
    """Financial dashboard"""
    return render_template('pages/admin/financial/index.html')

@pages_bp.route('/admin/feedback')
@login_required(roles=['admin', 'manager', 'organizer', 'staff'])
@safe_route()
def admin_feedback():
    """Feedback analytics page"""
    feedback_list = db_service.get_feedback(limit=1000)
    
    # Enrich with event data
    for feedback in feedback_list:
        event = db_service.get_event(feedback.get('event_id', ''))
        feedback['event'] = event
    
    return render_template('pages/admin/feedback_analytics/index.html', feedback=feedback_list)

@pages_bp.route('/admin/students')
@login_required(roles=['admin', 'manager', 'organizer', 'staff'])
@safe_route()
def admin_students():
    """Student management page"""
    from mongodb_service import mongodb_service
    students = mongodb_service.find_many('students', limit=1000, sort=[('created_at', -1)])
    return render_template('pages/admin/students/index.html', students=students)

@pages_bp.route('/staff/students')
@login_required(roles=['staff'])
@safe_route()
def staff_students():
    """Staff student management page"""
    from mongodb_service import mongodb_service
    students = mongodb_service.find_many('students', limit=1000, sort=[('created_at', -1)])
    return render_template('pages/admin/students/index.html', students=students)

@pages_bp.route('/admin/organizers')
@login_required(roles=['admin', 'manager'])
@safe_route()
def admin_organizers():
    """Organizer and Manager management page"""
    from mongodb_service import mongodb_service
    
    # Get all organizers and managers
    organizers = mongodb_service.find_many('users', 
        query={'role': {'$in': ['organizer', 'manager']}}, 
        limit=1000, 
        sort=[('created_at', -1)])
    
    # Count assigned events for each organizer/manager
    for organizer in organizers:
        organizer_id = organizer.get('_id')
        assigned_count = mongodb_service.count('events', {'organizer_id': organizer_id})
        organizer['assigned_events'] = assigned_count
    
    return render_template('pages/admin/organizers/index.html', organizers=organizers)

@pages_bp.route('/admin/organizers/add', methods=['POST'])
@login_required(roles=['admin', 'manager'])
@safe_route()
def admin_add_organizer():
    """Add new organizer or manager"""
    from mongodb_service import mongodb_service
    from bcrypt_helper import bcrypt
    import secrets
    from datetime import datetime
    
    try:
        organizer_id = sanitize_string(request.form.get('organizer_id', ''), 50).strip()
        full_name = sanitize_string(request.form.get('full_name', ''), 100).strip()
        email = request.form.get('email', '').strip().lower()
        username = sanitize_string(request.form.get('username', ''), 50).strip()
        role = request.form.get('role', 'organizer').strip()
        password = request.form.get('password', '').strip()
        
        # Validation
        if not organizer_id or not full_name or not email or not username or not password:
            return jsonify({'success': False, 'message': 'All required fields must be filled'}), 400
        
        if role not in ['organizer', 'manager']:
            return jsonify({'success': False, 'message': 'Invalid role. Must be organizer or manager'}), 400
        
        # Check if organizer_id already exists
        existing_org_id = mongodb_service.find_one('users', {'organizer_id': organizer_id})
        if existing_org_id:
            return jsonify({'success': False, 'message': 'Organizer ID already exists'}), 400
        
        # Check if email already exists
        existing_email = mongodb_service.find_one('users', {'email': email})
        if existing_email:
            return jsonify({'success': False, 'message': 'Email already registered'}), 400
        
        # Check if username already exists
        existing_username = mongodb_service.find_one('users', {'username': username})
        if existing_username:
            return jsonify({'success': False, 'message': 'Username already exists'}), 400
        
        # Hash password
        password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        
        # Create organizer/manager user
        user_data = {
            '_id': secrets.token_urlsafe(16),
            'email': email,
            'password_hash': password_hash,
            'role': role,
            'username': username,
            'full_name': full_name,
            'organizer_id': organizer_id,
            'is_active': True,
            'created_at': datetime.utcnow().isoformat()
        }
        
        result = mongodb_service.insert_one('users', user_data)
        
        if result:
            return jsonify({'success': True, 'message': f'{role.capitalize()} created successfully'})
        else:
            return jsonify({'success': False, 'message': 'Failed to create organizer/manager'}), 500
            
    except Exception as e:
        print(f"Error creating organizer/manager: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': str(e)}), 500

@pages_bp.route('/admin/organizers/list', methods=['GET'])
@login_required(roles=['admin', 'manager'])
@safe_route()
def admin_organizers_list():
    """Get list of organizers/managers for assignment"""
    from mongodb_service import mongodb_service
    
    try:
        # Get all active organizers and managers
        organizers = mongodb_service.find_many('users', 
            query={'role': {'$in': ['organizer', 'manager']}, 'is_active': True}, 
            limit=1000)
        
        organizer_list = []
        for org in organizers:
            organizer_id = org.get('_id')
            assigned_count = mongodb_service.count('events', {'organizer_id': organizer_id})
            organizer_list.append({
                '_id': organizer_id,
                'full_name': org.get('full_name', org.get('username', 'Unknown')),
                'email': org.get('email', ''),
                'organizer_id': org.get('organizer_id', ''),
                'role': org.get('role', 'organizer'),
                'assigned_events': assigned_count
            })
        
        return jsonify({'success': True, 'organizers': organizer_list})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@pages_bp.route('/admin/events/<event_id>/assign', methods=['POST'])
@login_required(roles=['admin', 'manager'])
@safe_route()
def admin_assign_event(event_id):
    """Assign event to organizer/manager"""
    from mongodb_service import mongodb_service
    from datetime import datetime
    
    try:
        data = request.get_json()
        organizer_id = data.get('organizer_id')
        
        if not organizer_id:
            return jsonify({'success': False, 'message': 'Organizer ID is required'}), 400
        
        # Verify organizer/manager exists
        organizer = mongodb_service.find_one('users', {
            '_id': organizer_id, 
            'role': {'$in': ['organizer', 'manager']}
        })
        if not organizer:
            return jsonify({'success': False, 'message': 'Organizer/Manager not found'}), 404
        
        # Get event
        event = db_service.get_event(event_id)
        if not event:
            return jsonify({'success': False, 'message': 'Event not found'}), 404
        
        # Update event with assignment
        update_data = {
            'organizer_id': organizer_id,
            'updated_at': datetime.utcnow().isoformat()
        }
        
        db_service.update_event(event_id, update_data)
        
        return jsonify({'success': True, 'message': 'Event assigned successfully'})
        
    except Exception as e:
        print(f"Error assigning event: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': str(e)}), 500

@pages_bp.route('/admin/location/<event_id>')
@login_required(roles=['admin', 'manager', 'organizer', 'staff'])
@safe_route()
def admin_location(event_id):
    """Location details page"""
    event = db_service.get_event(event_id)
    if not event:
        flash('Event not found', 'error')
        return redirect(url_for('pages.admin_dashboard'))
    
    return render_template('pages/admin/location_details/index.html', event=event)

# ==================== Organizer/Manager Pages ====================

@pages_bp.route('/organizer/dashboard')
@login_required(roles=['organizer', 'manager'])
@safe_route()
def organizer_dashboard():
    """Organizer/Manager dashboard - view assigned events"""
    from mongodb_service import mongodb_service
    
    organizer_id = session['user_id']
    
    # Get statistics for assigned events
    assigned_count = mongodb_service.count('events', {'organizer_id': organizer_id})
    active = mongodb_service.count('events', {'organizer_id': organizer_id, 'status': 'active'})
    completed = mongodb_service.count('events', {'organizer_id': organizer_id, 'status': 'completed'})
    
    # Count upcoming events (active and future dates)
    from datetime import datetime
    now_iso = datetime.utcnow().isoformat()
    all_organizer_events = db_service.get_events(query={'organizer_id': organizer_id}, limit=1000)
    upcoming = sum(1 for event in all_organizer_events 
                   if event.get('status') in ['active', 'draft'] 
                   and event.get('start_date') 
                   and event.get('start_date') >= now_iso)
    
    # Get recent assigned events
    recent_events = db_service.get_events(
        query={'organizer_id': organizer_id},
        limit=10,
        sort=[('start_date', -1)]
    )
    
    stats = {
        'assigned': assigned_count,
        'active': active,
        'upcoming': upcoming,
        'completed': completed
    }
    
    return render_template('pages/organizer/dashboard/index.html', 
                         stats=stats, 
                         recent_events=recent_events)

@pages_bp.route('/organizer/events')
@login_required(roles=['organizer', 'manager'])
@safe_route()
def organizer_events():
    """Organizer/Manager view assigned events with filters"""
    from mongodb_service import mongodb_service
    
    organizer_id = session['user_id']
    status_filter = request.args.get('status', '')
    page = int(request.args.get('page', 1))
    
    # Build query
    query = {'organizer_id': organizer_id}
    if status_filter:
        query['status'] = status_filter
    
    # Get events
    all_events = db_service.get_events(query=query, limit=1000, sort=[('start_date', -1)])
    paginated = paginate(all_events, page, per_page=20)
    
    return render_template('pages/organizer/events/index.html',
                         events=paginated['items'],
                         pagination=paginated,
                         status_filter=status_filter)

# ==================== Event Registration ====================

@pages_bp.route('/crowd-prediction')
@safe_route()
def crowd_prediction():
    """Crowd prediction page"""
    return render_template('pages/crowd_prediction/index.html')

@pages_bp.route('/events/<event_id>/register', methods=['POST'])
@login_required()
@safe_route()
def register_for_event(event_id):
    """Register for an event"""
    event = db_service.get_event(event_id)
    if not event:
        flash('Event not found', 'error')
        return redirect(url_for('pages.events_grid'))
    
    user_id = session['user_id']
    
    # Check if already registered
    existing_booking = db_service.get_user_booking_for_event(user_id, event_id)
    if existing_booking:
        flash('You are already registered for this event', 'info')
        return redirect(url_for('pages.event_details', event_id=event_id))
    
    # Check capacity
    if event.get('capacity', 0) > 0:
        current_registered = db_service.db.count('bookings', {'event_id': event_id, 'status': 'confirmed'})
        if current_registered >= event['capacity']:
            flash('Event is full', 'error')
            return redirect(url_for('pages.event_details', event_id=event_id))
    
    # Get student info
    student = db_service.get_student_by_uid(user_id)
    if not student:
        flash('Student profile not found', 'error')
        return redirect(url_for('pages.event_details', event_id=event_id))
    
    # Create booking
    import secrets
    ticket_code = f"TKT-{secrets.token_urlsafe(8).upper()}"
    qr_payload = f"{ticket_code}|{event_id}|{user_id}"
    
    booking_data = {
        '_id': secrets.token_urlsafe(16),
        'user_id': user_id,
        'event_id': event_id,
        'student_name': student.get('full_name', ''),
        'student_id': student.get('student_id', ''),
        'email': student.get('email', ''),
        'phone': student.get('phone', ''),
        'department': student.get('department', ''),
        'status': 'pending',  # Will be confirmed by admin
        'ticket_code': ticket_code,
        'qr_payload': qr_payload
    }
    
    booking_id = db_service.create_booking(booking_data)
    
    # Create ticket
    ticket_data = {
        '_id': secrets.token_urlsafe(16),
        'booking_id': booking_id,
        'user_id': user_id,
        'event_id': event_id,
        'ticket_code': ticket_code,
        'qr_payload': qr_payload,
        'status': 'pending'
    }
    db_service.create_ticket(ticket_data)
    
    flash('Registration successful! Your booking is pending approval.', 'success')
    return redirect(url_for('pages.event_details', event_id=event_id))

