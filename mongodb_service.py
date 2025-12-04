"""
MongoDB service implementation
"""
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import ConnectionFailure, OperationFailure
from typing import Optional, Dict, Any, List
from datetime import datetime
import threading
from config import Config
from utils.cache_helper import cache
from utils.db_wrapper import safe_db_operation

class MongoDBService:
    """MongoDB service with connection pooling and caching"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(MongoDBService, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if hasattr(self, '_initialized'):
            return
        
        self._initialized = True
        self.config = Config()
        self.client: Optional[MongoClient] = None
        self.db = None
        self._connected = False
        # Don't connect immediately - use lazy connection
        # self._connect()
        # self._create_indexes()
    
    def _ensure_connected(self):
        """Ensure MongoDB connection is established (lazy connection)"""
        if self._connected and self.client is not None:
            try:
                # Quick check if connection is still alive
                self.client.admin.command('ping')
                return
            except:
                # Connection lost, reconnect
                self._connected = False
                self.client = None
                self.db = None
        
        if not self._connected:
            self._connect()
    
    def _connect(self):
        """Establish MongoDB connection with pooling"""
        try:
            # MongoDB Atlas requires SSL/TLS for mongodb+srv:// connections
            # PyMongo handles this automatically, but we can be explicit
            connection_options = {
                'maxPoolSize': self.config.DB_CONNECTION_POOL_MAX,
                'minPoolSize': self.config.DB_CONNECTION_POOL_MIN,
                'serverSelectionTimeoutMS': 10000,  # Increased timeout for Atlas
                'connectTimeoutMS': 10000,
                'socketTimeoutMS': self.config.DB_QUERY_TIMEOUT,
                'retryWrites': True,  # Recommended for MongoDB Atlas
            }
            
            # Build connection URI - ensure database name is in URI if not present
            uri = self.config.MONGODB_URI
            is_atlas = 'mongodb+srv://' in uri or getattr(self.config, 'MONGODB_MODE', 'local') == 'atlas'
            
            if is_atlas:
                # MongoDB Atlas - mongodb+srv automatically uses TLS
                # Ensure database name is in the URI
                if '/?' in uri or uri.endswith('/'):
                    # Database name might be missing, but we set it separately so it's OK
                    pass
            else:
                # Local MongoDB - do NOT enable TLS
                # Local MongoDB typically doesn't use TLS unless explicitly configured
                pass
            
            self.client = MongoClient(uri, **connection_options)
            # Test connection with longer timeout
            self.client.admin.command('ping')
            self.db = self.client[self.config.MONGODB_DATABASE]
            self._connected = True
            mode = "MongoDB Atlas" if is_atlas else "Local MongoDB"
            print(f"Successfully connected to {mode}")
        except Exception as e:
            self._connected = False
            # Don't raise immediately - allow app to start
            # Connection will be retried on first database operation
            print(f"Warning: Could not connect to MongoDB: {str(e)}")
            print("The application will start, but database operations may fail.")
            print("Connection will be retried on first database access.")
            mode = getattr(self.config, 'MONGODB_MODE', 'local')
            if mode == 'atlas':
                print("Note: If using MongoDB Atlas, ensure your IP is whitelisted in Atlas Network Access.")
            else:
                print("Note: Ensure MongoDB is running locally and accessible.")
    
    def _create_indexes(self):
        """Create database indexes for performance"""
        if not self._connected or self.db is None:
            return
            
        try:
            # Events indexes
            self._create_index_safe('events', [('start_date', ASCENDING)], 'start_date_idx')
            self._create_index_safe('events', [('status', ASCENDING)], 'status_idx')
            self._create_index_safe('events', [('start_date', ASCENDING), ('status', ASCENDING)], 'start_date_status_idx')
            
            # Bookings indexes
            self._create_index_safe('bookings', [('user_id', ASCENDING)], 'bookings_user_id_idx')
            self._create_index_safe('bookings', [('event_id', ASCENDING)], 'bookings_event_id_idx')
            self._create_index_safe('bookings', [('created_at', DESCENDING)], 'bookings_created_at_idx')
            # Handle the unique compound index - drop old auto-named index first
            try:
                self.db.bookings.drop_index('user_id_1_event_id_1')
            except:
                pass
            self._create_index_safe('bookings', [('user_id', ASCENDING), ('event_id', ASCENDING)], 'bookings_user_event_unique_idx', unique=True)
            
            # Students indexes
            self._create_index_safe('students', [('student_id', ASCENDING)], 'students_student_id_unique_idx', unique=True)
            self._create_index_safe('students', [('email', ASCENDING)], 'students_email_idx')
            
            # Users indexes
            self._create_index_safe('users', [('email', ASCENDING)], 'users_email_unique_idx', unique=True)
            
            # Tickets indexes
            self._create_index_safe('tickets', [('user_id', ASCENDING)], 'tickets_user_id_idx')
            self._create_index_safe('tickets', [('booking_id', ASCENDING)], 'tickets_booking_id_idx')
            self._create_index_safe('tickets', [('ticket_code', ASCENDING)], 'tickets_ticket_code_idx')
            
            # Feedback indexes
            self._create_index_safe('feedback', [('event_id', ASCENDING)], 'feedback_event_id_idx')
            self._create_index_safe('feedback', [('user_id', ASCENDING)], 'feedback_user_id_idx')
            self._create_index_safe('feedback', [('submitted_at', DESCENDING)], 'feedback_submitted_at_idx')
        except Exception as e:
            print(f"Warning: Could not create indexes: {str(e)}")
    
    def _create_index_safe(self, collection_name: str, index_spec: list, index_name: str, unique: bool = False):
        """Safely create an index, handling conflicts"""
        try:
            collection = self.db[collection_name]
            # Check if index already exists
            existing_indexes = list(collection.list_indexes())
            for idx in existing_indexes:
                if idx.get('name') == index_name:
                    # Index exists, check if properties match
                    if unique and not idx.get('unique'):
                        # Drop and recreate with unique
                        try:
                            collection.drop_index(index_name)
                            collection.create_index(index_spec, name=index_name, unique=unique)
                        except Exception as drop_error:
                            # If drop fails, try to create anyway (might work)
                            try:
                                collection.create_index(index_spec, name=index_name, unique=unique)
                            except:
                                pass
                    return  # Index already exists
            
            # Index doesn't exist, create it
            collection.create_index(index_spec, name=index_name, unique=unique)
        except Exception as e:
            # Ignore index creation errors (index might already exist with different spec)
            # Only print if it's not a duplicate key error
            if 'duplicate key' not in str(e).lower() and 'already exists' not in str(e).lower():
                pass  # Silent fail for index conflicts
    
    @safe_db_operation(timeout_ms=2000)
    def find_one(self, collection: str, query: Dict[str, Any], projection: Optional[Dict] = None) -> Optional[Dict]:
        """Find one document"""
        self._ensure_connected()
        if self.db is None:
            return None
            
        cache_key = f"{collection}:{str(query)}"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached
        
        result = self.db[collection].find_one(query, projection)
        if result and '_id' in result:
            result['_id'] = str(result['_id'])
        
        if result:
            cache.set(cache_key, result, ttl=300)  # 5 min cache for single docs
        
        return result
    
    @safe_db_operation(timeout_ms=3000)
    def find_many(self, collection: str, query: Dict[str, Any] = None, 
                  projection: Optional[Dict] = None, sort: Optional[List] = None,
                  limit: int = 100, skip: int = 0) -> List[Dict]:
        """Find multiple documents"""
        self._ensure_connected()
        if self.db is None:
            return []
            
        if query is None:
            query = {}
        
        result = self.db[collection].find(query, projection)
        
        if sort:
            result = result.sort(sort)
        
        result = result.skip(skip).limit(limit)
        
        documents = []
        for doc in result:
            if '_id' in doc:
                doc['_id'] = str(doc['_id'])
            documents.append(doc)
        
        return documents
    
    @safe_db_operation(timeout_ms=2000)
    def insert_one(self, collection: str, document: Dict[str, Any]) -> str:
        """Insert one document"""
        self._ensure_connected()
        if self.db is None:
            raise ConnectionError("MongoDB connection not available")
            
        document['created_at'] = datetime.utcnow().isoformat()
        result = self.db[collection].insert_one(document)
        
        # Invalidate cache
        cache.invalidate_pattern(f"{collection}:")
        
        return str(result.inserted_id)
    
    @safe_db_operation(timeout_ms=2000)
    def update_one(self, collection: str, query: Dict[str, Any], update: Dict[str, Any]) -> bool:
        """Update one document"""
        self._ensure_connected()
        if self.db is None:
            raise ConnectionError("MongoDB connection not available")
            
        if '$set' not in update:
            update['$set'] = {}
        update['$set']['updated_at'] = datetime.utcnow().isoformat()
        result = self.db[collection].update_one(query, update)
        
        # Invalidate cache
        cache.invalidate_pattern(f"{collection}:")
        
        return result.modified_count > 0
    
    @safe_db_operation(timeout_ms=2000)
    def delete_one(self, collection: str, query: Dict[str, Any]) -> bool:
        """Delete one document"""
        self._ensure_connected()
        if self.db is None:
            raise ConnectionError("MongoDB connection not available")
            
        result = self.db[collection].delete_one(query)
        
        # Invalidate cache
        cache.invalidate_pattern(f"{collection}:")
        
        return result.deleted_count > 0
    
    @safe_db_operation(timeout_ms=3000)
    def count(self, collection: str, query: Dict[str, Any] = None) -> int:
        """Count documents"""
        self._ensure_connected()
        if self.db is None:
            return 0
            
        if query is None:
            query = {}
        return self.db[collection].count_documents(query)
    
    @safe_db_operation(timeout_ms=3000)
    def aggregate(self, collection: str, pipeline: List[Dict]) -> List[Dict]:
        """Aggregate documents"""
        self._ensure_connected()
        if self.db is None:
            return []
            
        result = self.db[collection].aggregate(pipeline)
        documents = []
        for doc in result:
            if '_id' in doc:
                doc['_id'] = str(doc['_id'])
            documents.append(doc)
        return documents

# Global instance - connection will be lazy (on first use)
mongodb_service = MongoDBService()

# Try to create indexes on first connection (non-blocking)
def _initialize_indexes():
    """Initialize indexes after first connection"""
    try:
        mongodb_service._ensure_connected()
        if mongodb_service._connected:
            mongodb_service._create_indexes()
    except:
        pass  # Indexes will be created when connection is established

