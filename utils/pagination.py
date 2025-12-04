"""
Pagination utilities
"""
from typing import List, Dict, Any
from math import ceil

def paginate(items: List[Any], page: int, per_page: int = 12) -> Dict[str, Any]:
    """
    Paginate a list of items
    
    Args:
        items: List of items to paginate
        page: Current page number (1-indexed)
        per_page: Items per page
    
    Returns:
        Dictionary with paginated data and metadata
    """
    if page < 1:
        page = 1
    
    total_items = len(items)
    total_pages = ceil(total_items / per_page) if total_items > 0 else 1
    
    if page > total_pages:
        page = total_pages
    
    start_idx = (page - 1) * per_page
    end_idx = start_idx + per_page
    
    paginated_items = items[start_idx:end_idx]
    
    return {
        'items': paginated_items,
        'page': page,
        'per_page': per_page,
        'total_items': total_items,
        'total_pages': total_pages,
        'has_prev': page > 1,
        'has_next': page < total_pages,
        'prev_page': page - 1 if page > 1 else None,
        'next_page': page + 1 if page < total_pages else None
    }

