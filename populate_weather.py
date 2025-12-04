"""
Script to populate existing events with random weather values
Run this script to add weather field to all existing events in the database
"""
import os
import sys
import random
from config import Config

# Initialize MongoDB connection
def init_mongodb():
    """Initialize MongoDB connection"""
    from mongodb_service import mongodb_service
    return mongodb_service

# Weather options that match the model training data
WEATHER_OPTIONS = ['sunny', 'cloudy', 'rainy', 'storm', 'foggy']

def populate_weather():
    """Populate weather field for all events that don't have it"""
    print("Initializing MongoDB connection...")
    mongodb_service = init_mongodb()
    
    # Get all events
    events = mongodb_service.find_many('events', {})
    print(f"Found {len(events)} events")
    
    updated_count = 0
    for event in events:
        # Skip if weather already exists
        if event.get('weather'):
            print(f"Event '{event.get('title', 'Unknown')}' already has weather: {event.get('weather')}")
            continue
        
        # Assign random weather
        weather = random.choice(WEATHER_OPTIONS)
        
        # Update event
        result = mongodb_service.update_one('events', {'_id': event['_id']}, {'$set': {'weather': weather}})
        
        if result:
            updated_count += 1
            print(f"Updated event '{event.get('title', 'Unknown')}' with weather: {weather}")
        else:
            print(f"Failed to update event '{event.get('title', 'Unknown')}'")
    
    print(f"\nCompleted! Updated {updated_count} events with weather information.")

if __name__ == '__main__':
    # Prompt for MongoDB configuration if needed
    if not hasattr(Config, 'MONGODB_URI') or not Config.MONGODB_URI:
        from app import prompt_mongodb_config
        prompt_mongodb_config()
    
    print("="*60)
    print("Populate Weather for Events")
    print("="*60)
    print("\nThis script will add random weather values to all events")
    print("that don't already have a weather field.\n")
    
    response = input("Do you want to continue? (yes/no): ").strip().lower()
    if response in ['yes', 'y']:
        populate_weather()
    else:
        print("Operation cancelled.")

