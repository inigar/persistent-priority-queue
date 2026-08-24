from module import PersistentPriorityQueue

db_config = {
    "dbname": "pq_db",
    "user": "postgres",
    "password": "yourpassword",
    "host": "localhost",
    "port": 5432
}

pq = PersistentPriorityQueue(db_config)

# 1. Insert items
pq.insert("task_1", "Render video", priority=10)
pq.insert("task_2", "Send critical security email", priority=1)
pq.insert("task_3", "Clean up temp cache", priority=50)

# 2. Peek min priority (lowest priority number = urgent)
print(pq.peek(mode="min"))  # task_2

# 3. Update task priority dynamically
pq.update("task_1", new_priority=0)  # Make task_1 top priority

# 4. Extract min
item = pq.extract_min()  # Extracts task_1
print(f"Extracted: {item}")

# 5. Check empty
print(pq.is_empty())  # False
