"""Queue manager for handling concurrent user requests."""
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime
from collections import deque

from loguru import logger
from config import settings


class QueueManager:
    """Manages request queue and concurrent user limits."""
    
    def __init__(self):
        """Initialize queue manager."""
        self.max_concurrent = settings.max_concurrent_users
        self.active_requests = 0
        self.request_queue = deque()
        self.semaphore = asyncio.Semaphore(self.max_concurrent)
        logger.info(f"QueueManager initialized (max concurrent: {self.max_concurrent})")
    
    async def process_request(self, request_id: str, task_func, *args, **kwargs):
        """Process request with concurrency control."""
        queue_position = len(self.request_queue)
        
        # Add to queue
        self.request_queue.append({
            'request_id': request_id,
            'queued_at': datetime.utcnow()
        })
        
        logger.info(f"Request {request_id} added to queue (position: {queue_position})")
        
        try:
            async with self.semaphore:
                # Remove from queue when processing starts
                if self.request_queue and self.request_queue[0]['request_id'] == request_id:
                    self.request_queue.popleft()
                
                self.active_requests += 1
                logger.info(f"Processing request {request_id} (active: {self.active_requests})")
                
                # Execute the task
                result = await task_func(*args, **kwargs)
                
                return result
        
        finally:
            self.active_requests -= 1
            logger.info(f"Completed request {request_id} (active: {self.active_requests})")
    
    def get_queue_status(self) -> Dict[str, Any]:
        """Get current queue status."""
        return {
            'active_requests': self.active_requests,
            'queued_requests': len(self.request_queue),
            'max_concurrent': self.max_concurrent,
            'queue': [
                {
                    'request_id': item['request_id'],
                    'wait_time_seconds': (datetime.utcnow() - item['queued_at']).total_seconds()
                }
                for item in list(self.request_queue)[:5]  # Show first 5
            ]
        }
    
    def estimate_wait_time(self) -> Optional[float]:
        """Estimate wait time for new requests."""
        if self.active_requests < self.max_concurrent:
            return 0.0
        
        # Simple estimation: average processing time * queue position
        avg_processing_time = 3.0  # seconds (estimate)
        queue_position = len(self.request_queue)
        
        return queue_position * avg_processing_time


# Global queue manager instance
queue_manager = QueueManager()
