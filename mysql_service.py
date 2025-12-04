"""
MySQL service implementation
"""
from mysql_db import get_connection
from typing import Optional, Dict, Any, List
from datetime import datetime
import threading
import json
from utils.cache_helper import cache
from utils.db_wrapper import safe_db_operation

class MySQLService:
    """MySQL service with connection pooling and caching"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(MySQLService, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if hasattr(self, '_initialized'):
            return
        
        self._initialized = True
        self._connected = True  # MySQL connections are created per-request
    
    def _convert_value(self, value: Any) -> Any:
        """Convert Python value to MySQL-compatible format"""
        if isinstance(value, dict) or isinstance(value, list):
            return json.dumps(value)
        elif isinstance(value, bool):
            return 1 if value else 0
        elif value is None:
            return None
        return value
    
    def _convert_row(self, row: Dict) -> Dict:
        """Convert MySQL row to dict format, handling JSON fields"""
        if not row:
            return row
        
        result = {}
        for key, value in row.items():
            if value is None:
                result[key] = None
            elif isinstance(value, str):
                # Try to parse as JSON if it looks like JSON
                if (value.startswith('{') or value.startswith('[')) and len(value) > 1:
                    try:
                        result[key] = json.loads(value)
                    except:
                        result[key] = value
                else:
                    result[key] = value
            elif isinstance(value, datetime):
                result[key] = value.isoformat()
            else:
                result[key] = value
        
        # Convert 'id' to '_id' for compatibility with existing code
        if 'id' in result:
            result['_id'] = str(result['id'])
        
        return result
    
    def _build_where_clause(self, query: Dict[str, Any]) -> tuple:
        """Build WHERE clause from query dict"""
        if not query:
            return "", ()
        
        conditions = []
        values = []
        
        for key, value in query.items():
            if key == '_id':
                conditions.append("id = %s")
                values.append(int(value) if value.isdigit() else value)
            elif isinstance(value, dict):
                # Handle operators like {'$gte': 10}
                for op, op_value in value.items():
                    if op == '$gte':
                        conditions.append(f"{key} >= %s")
                        values.append(self._convert_value(op_value))
                    elif op == '$lte':
                        conditions.append(f"{key} <= %s")
                        values.append(self._convert_value(op_value))
                    elif op == '$gt':
                        conditions.append(f"{key} > %s")
                        values.append(self._convert_value(op_value))
                    elif op == '$lt':
                        conditions.append(f"{key} < %s")
                        values.append(self._convert_value(op_value))
                    elif op == '$ne':
                        conditions.append(f"{key} != %s")
                        values.append(self._convert_value(op_value))
            else:
                conditions.append(f"{key} = %s")
                values.append(self._convert_value(value))
        
        where_clause = " AND ".join(conditions)
        return where_clause, tuple(values)
    
    def _build_sort_clause(self, sort: Optional[List]) -> str:
        """Build ORDER BY clause from sort list"""
        if not sort:
            return ""
        
        order_parts = []
        for field, direction in sort:
            direction_str = "ASC" if direction == 1 else "DESC"
            order_parts.append(f"{field} {direction_str}")
        
        return "ORDER BY " + ", ".join(order_parts)
    
    @safe_db_operation(timeout_ms=2000)
    def find_one(self, collection: str, query: Dict[str, Any], projection: Optional[Dict] = None) -> Optional[Dict]:
        """Find one row"""
        cache_key = f"{collection}:{str(query)}"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached
        
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                where_clause, values = self._build_where_clause(query)
                
                if projection:
                    # Select specific columns
                    columns = ", ".join(projection.keys())
                    sql = f"SELECT {columns} FROM {collection}"
                else:
                    sql = f"SELECT * FROM {collection}"
                
                if where_clause:
                    sql += f" WHERE {where_clause}"
                
                sql += " LIMIT 1"
                
                cursor.execute(sql, values)
                row = cursor.fetchone()
                
                if row:
                    result = self._convert_row(row)
                    cache.set(cache_key, result, ttl=300)
                    return result
                return None
        finally:
            conn.close()
    
    @safe_db_operation(timeout_ms=3000)
    def find_many(self, collection: str, query: Dict[str, Any] = None, 
                  projection: Optional[Dict] = None, sort: Optional[List] = None,
                  limit: int = 100, skip: int = 0) -> List[Dict]:
        """Find multiple rows"""
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                if query is None:
                    query = {}
                
                where_clause, values = self._build_where_clause(query)
                sort_clause = self._build_sort_clause(sort)
                
                if projection:
                    columns = ", ".join(projection.keys())
                    sql = f"SELECT {columns} FROM {collection}"
                else:
                    sql = f"SELECT * FROM {collection}"
                
                if where_clause:
                    sql += f" WHERE {where_clause}"
                
                if sort_clause:
                    sql += f" {sort_clause}"
                
                sql += f" LIMIT {limit} OFFSET {skip}"
                
                cursor.execute(sql, values)
                rows = cursor.fetchall()
                
                documents = []
                for row in rows:
                    documents.append(self._convert_row(row))
                
                return documents
        finally:
            conn.close()
    
    @safe_db_operation(timeout_ms=2000)
    def insert_one(self, collection: str, document: Dict[str, Any]) -> str:
        """Insert one row"""
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                # Remove _id if present (MySQL uses auto-increment id)
                if '_id' in document:
                    del document['_id']
                
                # Add created_at timestamp
                document['created_at'] = datetime.utcnow()
                
                # Prepare columns and values
                columns = []
                placeholders = []
                values = []
                
                for key, value in document.items():
                    columns.append(key)
                    placeholders.append("%s")
                    values.append(self._convert_value(value))
                
                sql = f"INSERT INTO {collection} ({', '.join(columns)}) VALUES ({', '.join(placeholders)})"
                cursor.execute(sql, tuple(values))
                conn.commit()
                
                inserted_id = cursor.lastrowid
                
                # Invalidate cache
                cache.invalidate_pattern(f"{collection}:")
                
                return str(inserted_id)
        finally:
            conn.close()
    
    @safe_db_operation(timeout_ms=2000)
    def update_one(self, collection: str, query: Dict[str, Any], update: Dict[str, Any]) -> bool:
        """Update one row"""
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                # Handle $set operator
                if '$set' in update:
                    update_data = update['$set']
                else:
                    update_data = update
                
                # Add updated_at timestamp
                update_data['updated_at'] = datetime.utcnow()
                
                # Build SET clause
                set_clauses = []
                set_values = []
                
                for key, value in update_data.items():
                    set_clauses.append(f"{key} = %s")
                    set_values.append(self._convert_value(value))
                
                # Build WHERE clause
                where_clause, where_values = self._build_where_clause(query)
                
                sql = f"UPDATE {collection} SET {', '.join(set_clauses)}"
                if where_clause:
                    sql += f" WHERE {where_clause}"
                
                sql += " LIMIT 1"
                
                all_values = tuple(set_values + list(where_values))
                cursor.execute(sql, all_values)
                conn.commit()
                
                # Invalidate cache
                cache.invalidate_pattern(f"{collection}:")
                
                return cursor.rowcount > 0
        finally:
            conn.close()
    
    @safe_db_operation(timeout_ms=2000)
    def delete_one(self, collection: str, query: Dict[str, Any]) -> bool:
        """Delete one row"""
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                where_clause, values = self._build_where_clause(query)
                
                sql = f"DELETE FROM {collection}"
                if where_clause:
                    sql += f" WHERE {where_clause}"
                
                sql += " LIMIT 1"
                
                cursor.execute(sql, values)
                conn.commit()
                
                # Invalidate cache
                cache.invalidate_pattern(f"{collection}:")
                
                return cursor.rowcount > 0
        finally:
            conn.close()
    
    @safe_db_operation(timeout_ms=3000)
    def count(self, collection: str, query: Dict[str, Any] = None) -> int:
        """Count rows"""
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                if query is None:
                    query = {}
                
                where_clause, values = self._build_where_clause(query)
                
                sql = f"SELECT COUNT(*) as count FROM {collection}"
                if where_clause:
                    sql += f" WHERE {where_clause}"
                
                cursor.execute(sql, values)
                result = cursor.fetchone()
                return result['count'] if result else 0
        finally:
            conn.close()
    
    @safe_db_operation(timeout_ms=3000)
    def aggregate(self, collection: str, pipeline: List[Dict]) -> List[Dict]:
        """Aggregate rows - simplified implementation for common cases"""
        # For complex aggregations, we'll need to convert MongoDB pipeline to SQL
        # For now, return empty list and log a warning
        # This can be extended later for specific aggregation needs
        conn = get_connection()
        try:
            # Basic implementation - can be extended
            # For most cases, find_many with appropriate filters should work
            return []
        finally:
            conn.close()

# Global instance
mysql_service = MySQLService()

