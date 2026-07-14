# Section 2: Architecture Design

## Job Queue Choice: Celery + Redis
I chose Celery with Redis over Django Q. Celery provides robust configuration for task routing, exponential backoff, and dead-letter queues. To handle crash resilience, I configured `acks_late=True` and `task_reject_on_worker_lost=True`. This ensures that if a worker process is SIGKILL'd mid-execution, the task remains unacknowledged in Redis and is re-queued immediately without data loss.

## Rate Limiter Approach: Sliding Window (Option B)
I chose the Sliding Window using Redis Sorted Sets (ZSET).
1. **Why this approach?** Token bucket and Fixed Window can allow bursts across a minute boundary. The Sliding Window strictly enforces the 200 per rolling minute limit.
2. **Atomicity**: I guarantee atomicity using a Redis `pipeline()`. The operations execute sequentially without context switching, preventing race conditions.
3. **Redis Failure**: If Redis crashes, the application throws an exception, failing closed. For emails, failing closed prevents us from exceeding third-party limits and getting our IP banned.