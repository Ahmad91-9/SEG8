"""
Database abstraction layer
"""
from typing import Optional, Dict, Any, List
from mongodb_service import mongodb_service

class DatabaseService:
    """Database service abstraction layer"""
    
    def __init__(self):
        self.db = mongodb_service
    
    # User operations
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email"""
        return self.db.find_one('users', {'email': email})
    
    def get_user_by_id(self, uid: str) -> Optional[Dict]:
        """Get user by ID"""
        return self.db.find_one('users', {'_id': uid})
    
    def create_user(self, user_data: Dict[str, Any]) -> str:
        """Create new user"""
        return self.db.insert_one('users', user_data)
    
    # Student operations
    def get_student_by_email(self, email: str) -> Optional[Dict]:
        """Get student by email"""
        return self.db.find_one('students', {'email': email})
    
    def get_student_by_id(self, student_id: str) -> Optional[Dict]:
        """Get student by student ID"""
        return self.db.find_one('students', {'student_id': student_id})
    
    def get_student_by_uid(self, uid: str) -> Optional[Dict]:
        """Get student by UID"""
        return self.db.find_one('students', {'_id': uid})
    
    def create_student(self, student_data: Dict[str, Any]) -> str:
        """Create new student"""
        return self.db.insert_one('students', student_data)
    
    # Event operations
    def get_event(self, event_id: str) -> Optional[Dict]:
        """Get event by ID"""
        return self.db.find_one('events', {'_id': event_id})
    
    def get_events(self, query: Dict[str, Any] = None, limit: int = 100, 
                   skip: int = 0, sort: List = None) -> List[Dict]:
        """Get events with filtering"""
        if sort is None:
            sort = [('start_date', 1)]
        return self.db.find_many('events', query, sort=sort, limit=limit, skip=skip)
    
    def create_event(self, event_data: Dict[str, Any]) -> str:
        """Create new event"""
        return self.db.insert_one('events', event_data)
    
    def update_event(self, event_id: str, update_data: Dict[str, Any]) -> bool:
        """Update event"""
        return self.db.update_one('events', {'_id': event_id}, {'$set': update_data})
    
    def delete_event(self, event_id: str) -> bool:
        """Delete event"""
        return self.db.delete_one('events', {'_id': event_id})
    
    # Booking operations
    def get_booking(self, booking_id: str) -> Optional[Dict]:
        """Get booking by ID"""
        return self.db.find_one('bookings', {'_id': booking_id})
    
    def get_bookings(self, query: Dict[str, Any] = None, limit: int = 100, 
                     skip: int = 0, sort: List = None) -> List[Dict]:
        """Get bookings with filtering"""
        if sort is None:
            sort = [('created_at', -1)]
        return self.db.find_many('bookings', query, sort=sort, limit=limit, skip=skip)
    
    def get_user_booking_for_event(self, user_id: str, event_id: str) -> Optional[Dict]:
        """Get user's booking for specific event"""
        return self.db.find_one('bookings', {'user_id': user_id, 'event_id': event_id})
    
    def create_booking(self, booking_data: Dict[str, Any]) -> str:
        """Create new booking"""
        return self.db.insert_one('bookings', booking_data)
    
    def update_booking(self, booking_id: str, update_data: Dict[str, Any]) -> bool:
        """Update booking"""
        return self.db.update_one('bookings', {'_id': booking_id}, {'$set': update_data})
    
    # Ticket operations
    def get_ticket(self, ticket_id: str) -> Optional[Dict]:
        """Get ticket by ID"""
        return self.db.find_one('tickets', {'_id': ticket_id})
    
    def get_tickets_by_user(self, user_id: str) -> List[Dict]:
        """Get all tickets for user"""
        return self.db.find_many('tickets', {'user_id': user_id}, sort=[('created_at', -1)])
    
    def create_ticket(self, ticket_data: Dict[str, Any]) -> str:
        """Create new ticket"""
        return self.db.insert_one('tickets', ticket_data)
    
    # Feedback operations
    def create_feedback(self, feedback_data: Dict[str, Any]) -> str:
        """Create new feedback"""
        return self.db.insert_one('feedback', feedback_data)
    
    def get_feedback(self, query: Dict[str, Any] = None, limit: int = 100) -> List[Dict]:
        """Get feedback with filtering"""
        return self.db.find_many('feedback', query, sort=[('submitted_at', -1)], limit=limit)
    
    # Statistics operations
    def get_stats(self) -> Dict[str, int]:
        """Get statistics for landing page"""
        return {
            'total_students': self.db.count('students'),
            'total_events': self.db.count('events'),
            'active_events': self.db.count('events', {'status': 'active'}),
            'total_venues': self.db.count('locations')
        }
    
    def count_events_by_status(self, status: str) -> int:
        """Count events by status"""
        return self.db.count('events', {'status': status})
    
    def count_bookings_by_status(self, status: str) -> int:
        """Count bookings by status"""
        return self.db.count('bookings', {'status': status})

# Global instance
db_service = DatabaseService()

