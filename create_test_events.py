"""
Script to create test events for Ventixe Event Management System
Run this script after creating an admin account to populate the database with test events.
"""
import sys
from database_service import db_service
import secrets
from datetime import datetime, timedelta

def create_test_events():
    """Create sample test events"""
    
    # Sample events data
    events = [
        {
            'title': 'Spring Tech Conference 2024',
            'description': 'A comprehensive technology conference featuring talks on AI, Web Development, and Cloud Computing. Join industry experts for a day of learning and networking.',
            'category': 'Conference',
            'start_date': (datetime.now() + timedelta(days=30)).isoformat(),
            'end_date': (datetime.now() + timedelta(days=30, hours=8)).isoformat(),
            'location': 'University Main Auditorium',
            'capacity': 200,
            'price': 25.00,
            'status': 'active',
            'image_url': 'https://images.unsplash.com/photo-1505373877841-8d25f7d46678?w=800'
        },
        {
            'title': 'Hackathon 2024',
            'description': '48-hour coding competition. Build innovative solutions, win prizes, and network with fellow developers. Open to all skill levels.',
            'category': 'Competition',
            'start_date': (datetime.now() + timedelta(days=45)).isoformat(),
            'end_date': (datetime.now() + timedelta(days=47)).isoformat(),
            'location': 'Computer Science Building',
            'capacity': 100,
            'price': 10.00,
            'status': 'active',
            'image_url': 'https://images.unsplash.com/photo-1522202176988-66273c2fd55f?w=800'
        },
        {
            'title': 'Career Fair',
            'description': 'Meet with top employers and explore career opportunities. Perfect for students and recent graduates looking to start their professional journey.',
            'category': 'Career',
            'start_date': (datetime.now() + timedelta(days=60)).isoformat(),
            'end_date': (datetime.now() + timedelta(days=60, hours=6)).isoformat(),
            'location': 'Student Center',
            'capacity': 300,
            'price': 0.00,
            'status': 'active',
            'image_url': 'https://images.unsplash.com/photo-1521737604893-d14cc237f11d?w=800'
        },
        {
            'title': 'Music Festival',
            'description': 'Annual music festival featuring local and national artists. Food, drinks, and live performances all day long.',
            'category': 'Entertainment',
            'start_date': (datetime.now() + timedelta(days=20)).isoformat(),
            'end_date': (datetime.now() + timedelta(days=20, hours=12)).isoformat(),
            'location': 'Campus Green',
            'capacity': 500,
            'price': 15.00,
            'status': 'active',
            'image_url': 'https://images.unsplash.com/photo-1470229722913-7c0e2dbbafd3?w=800'
        },
        {
            'title': 'Workshop: Python for Beginners',
            'description': 'Learn Python programming from scratch. This workshop is perfect for beginners with no prior coding experience.',
            'category': 'Workshop',
            'start_date': (datetime.now() + timedelta(days=15)).isoformat(),
            'end_date': (datetime.now() + timedelta(days=15, hours=4)).isoformat(),
            'location': 'IT Lab Room 101',
            'capacity': 50,
            'price': 5.00,
            'status': 'active',
            'image_url': 'https://images.unsplash.com/photo-1526379095098-d400fd0bf935?w=800'
        },
        {
            'title': 'Graduation Ceremony',
            'description': 'Annual graduation ceremony to celebrate the achievements of our graduating class.',
            'category': 'Ceremony',
            'start_date': (datetime.now() + timedelta(days=90)).isoformat(),
            'end_date': (datetime.now() + timedelta(days=90, hours=3)).isoformat(),
            'location': 'Main Stadium',
            'capacity': 1000,
            'price': 0.00,
            'status': 'active',
            'image_url': 'https://images.unsplash.com/photo-1523050854058-8df90110c9f1?w=800'
        }
    ]
    
    created_count = 0
    
    for event_data in events:
        # Generate unique ID
        event_data['_id'] = secrets.token_urlsafe(16)
        event_data['registered'] = 0
        event_data['revenue'] = 0.0
        
        try:
            db_service.create_event(event_data)
            created_count += 1
            print(f"✅ Created: {event_data['title']}")
        except Exception as e:
            print(f"❌ Error creating '{event_data['title']}': {str(e)}")
    
    print(f"\n{'='*60}")
    print(f"Created {created_count} out of {len(events)} events successfully!")
    print(f"{'='*60}")
    print("\nYou can now view these events at: http://localhost:5000/events")
    
    return created_count > 0

if __name__ == '__main__':
    print("=" * 60)
    print("Ventixe Event Management System - Test Events Creator")
    print("=" * 60)
    print()
    print("This will create sample test events in the database.")
    print()
    
    confirm = input("Continue? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Cancelled.")
        sys.exit(0)
    
    print()
    
    try:
        create_test_events()
    except KeyboardInterrupt:
        print("\n\nCancelled.")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

