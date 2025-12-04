"""
Main Flask application for Ventixe Event Management System
"""
from flask import Flask
from config import Config
from bcrypt_helper import bcrypt
from db import get_connection
import os

def create_app(config_class=Config):
    """Application factory pattern"""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize Bcrypt with app
    bcrypt.init_app(app)
    
    # Configure Jinja2
    app.jinja_env.auto_reload = app.config.get('JINJA_ENV_AUTO_RELOAD', False)
    app.jinja_env.cache_size = app.config.get('JINJA_ENV_CACHE_SIZE', 400)
    app.jinja_env.trim_blocks = app.config.get('JINJA_ENV_TRIM_BLOCKS', True)
    app.jinja_env.lstrip_blocks = app.config.get('JINJA_ENV_LSTRIP_BLOCKS', True)
    
    # Register blueprints
    from blueprints.auth import auth_bp
    from blueprints.pages import pages_bp
    from blueprints.api import api_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp)
    
    # Register template helpers
    from template_helpers import register_helpers
    register_helpers(app)
    
    # Error handlers
    from utils.error_handler import register_error_handlers
    register_error_handlers(app)
    
    # Database test route
    @app.route("/db-test")
    def db_test():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 'Database connection successful!' AS message;")
        row = cursor.fetchone()
        conn.close()
        return row["message"]
    
    return app

def prompt_mongodb_config():
    """Prompt user to choose MongoDB connection type"""
    # Check if MONGODB_URI is set in environment (likely Atlas)
    env_uri = os.environ.get('MONGODB_URI')
    if env_uri and 'mongodb+srv://' in env_uri:
        # Auto-detect Atlas from environment variable
        print("\n" + "="*60)
        print("MongoDB Configuration")
        print("="*60)
        print("Detected MongoDB Atlas URI in environment variable.")
        Config.set_mongodb_mode('atlas', env_uri)
        print(f"✓ Using MongoDB Atlas (from MONGODB_URI environment variable)")
        print(f"  Database: {Config.MONGODB_DATABASE}")
        return
    
    print("\n" + "="*60)
    print("MongoDB Configuration")
    print("="*60)
    print("Choose your MongoDB connection type:")
    print("1. MongoDB Atlas (cloud)")
    print("2. Local MongoDB")
    print("="*60)
    
    while True:
        choice = input("\nEnter your choice (1 or 2): ").strip()
        
        if choice == '1':
            # MongoDB Atlas
            print("\nUsing MongoDB Atlas...")
            atlas_uri = os.environ.get('MONGODB_URI')
            
            if not atlas_uri:
                print("\nPlease provide your MongoDB Atlas connection string.")
                print("You can set it via environment variable MONGODB_URI")
                atlas_uri = input("Enter MongoDB Atlas URI (or press Enter to use environment variable): ").strip()
                
                if not atlas_uri:
                    # Check environment variable again
                    atlas_uri = os.environ.get('MONGODB_URI')
                    if not atlas_uri:
                        print("\nError: MongoDB Atlas URI is required!")
                        print("Please set MONGODB_URI environment variable or provide it when prompted.")
                        continue
            
            Config.set_mongodb_mode('atlas', atlas_uri)
            print(f"\n✓ Configured to use MongoDB Atlas")
            print(f"  Database: {Config.MONGODB_DATABASE}")
            return
            
        elif choice == '2':
            # Local MongoDB
            print("\nUsing Local MongoDB...")
            host = input(f"Enter MongoDB host (default: {Config.MONGODB_HOST}): ").strip() or Config.MONGODB_HOST
            port_input = input(f"Enter MongoDB port (default: {Config.MONGODB_PORT}): ").strip()
            port = int(port_input) if port_input else Config.MONGODB_PORT
            
            Config.MONGODB_HOST = host
            Config.MONGODB_PORT = port
            Config.set_mongodb_mode('local')
            print(f"\n✓ Configured to use Local MongoDB")
            print(f"  Host: {host}")
            print(f"  Port: {port}")
            print(f"  Database: {Config.MONGODB_DATABASE}")
            return
            
        else:
            print("Invalid choice. Please enter 1 or 2.")

if __name__ == '__main__':
    # Prompt for MongoDB configuration
    prompt_mongodb_config()
    
    app = create_app()
    
    # Preload ML models on startup
    try:
        from predict_crowd import preload_models
        preload_models()
    except Exception as e:
        print(f"Warning: Could not preload ML models: {e}")
        print("Models will be loaded on first prediction request.")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

