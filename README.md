# Persistent Priority Queue (PostgreSQL Implementation)

A thread-safe, crash-resilient persistent priority queue implemented in Python backed by PostgreSQL.

---

## Technical Overview & Implementation Details

### Data Structures & Trade-offs
In-memory priority queues typically use **Binary Heaps** or **Fibonacci Heaps** to achieve $O(\log N)$ insertions and extractions. However, in persistent databases:
- **B-Tree Indexes** are used to index `(priority, created_at)`.
- Finding and removing `min`/`max` takes **$O(\log N)$** time.
- Random updates and deletes via `item_id` take **$O(1)$** lookup time due to the Primary Key B-Tree index.

### Persistence & Concurrency
1. **Crash Resilience:** Every queue operation runs in a PostgreSQL transaction (`ACID`), ensuring state is never lost during power failures.
2. **Safe Concurrent Workers:** Extraction calls use `FOR UPDATE SKIP LOCKED`. This allows multiple consumer processes/threads to dequeue tasks in parallel without blocking each other or causing race conditions.

---

## Setup & Prerequisites

### 1. Requirements
- Python 3.8+
- PostgreSQL instance running

### 2. Installation
```bash
pip install -r requirements.txt
