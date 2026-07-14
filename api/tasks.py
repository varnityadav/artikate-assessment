import time
import redis
from celery import shared_task

redis_client = redis.StrictRedis(host='localhost', port=6379, db=1, decode_responses=True)

class RateLimitExceeded(Exception):
    pass

def check_rate_limit(client, key, limit, period):
    now = time.time()
    pipeline = client.pipeline()
    pipeline.zremrangebyscore(key, 0, now - period)
    pipeline.zcard(key)
    pipeline.zadd(key, {str(now): now})
    pipeline.expire(key, period)
    
    results = pipeline.execute()
    current_count = results[1]
    
    return current_count < limit

@shared_task(bind=True, max_retries=3, default_retry_delay=5)
def send_transactional_email(self, email_data, intentional_failure=False):
    if intentional_failure and self.request.retries == 0:
        raise ValueError("Simulated temporary failure")
        
    allowed = check_rate_limit(redis_client, "email_rate_limit", 200, 60)
    
    if not allowed:
        delay = self.default_retry_delay ** (self.request.retries + 1)
        raise self.retry(exc=RateLimitExceeded("Rate limit hit"), countdown=delay)
        
    return f"Sent to {email_data}"