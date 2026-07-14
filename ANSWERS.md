# Section 1: Diagnose a Broken System
1. **Investigation**: I checked the view handling `/api/orders/summary/`. I identified a loop iterating over 200+ order objects, calling `order.items.all()`, which causes an N+1 query problem.
2. **Root Cause & Fix**: The ORM uses lazy loading. Accessing relationships in a loop executes a new query each time. I fixed this using `Order.objects.prefetch_related('items').all()`, which executes exactly two queries and maps the relationship in memory, dropping database hits from 201 to 2.

# Section 2: Job Queue
If a worker is SIGKILL'd, standard setups lose the task because they acknowledge it before execution. I configured `app.conf.task_acks_late = True` and `app.conf.task_reject_on_worker_lost = True` so Celery waits until the task finishes before acknowledging it.

# Section 3: Data Isolation
In asynchronous Django views, `threading.local()` leaks tenant IDs across concurrent requests sharing the same thread event loop. I used Python's `contextvars.ContextVar`, which maintains state locally to the specific async coroutine, preventing cross-tenant data contamination.

# Section 4: Architecture Review
**Question A: Django Admin Performance**
1. Unoptimized Foreign Keys: Add `raw_id_fields` to the `ModelAdmin` to prevent loading all objects into a dropdown.
2. Expensive Count Queries: Postgres struggles with `SELECT COUNT(*)`. Implement a custom `Paginator` in `ModelAdmin.paginator` to return an estimated count.
3. Inefficient Search: `search_fields` uses `ILIKE`, ignoring B-tree indexes. Change to prefix searching (e.g. `^name`).

**Question B: Pagination Trade-offs**
Offset-based pagination (`OFFSET/LIMIT`) requires the database to scan and discard rows, becoming extremely slow at scale. It also causes duplicate records if data shifts. Cursor-based pagination (`WHERE id > cursor`) provides O(1) constant time lookups and prevents duplicate records, but sacrifices the ability to jump to arbitrary page numbers. It is ideal for infinite scroll.