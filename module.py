import psycopg2
import psycopg2.extras
from typing import Optional, Dict, Any, Tuple


class PersistentPriorityQueue:
    """
    A PostgreSQL-backed Persistent Priority Queue.
    Supports standard priority queue operations with ACID durability and concurrency safety.
    """

    def __init__(self, db_config: Dict[str, Any]):
        """
        Initialize the connection to PostgreSQL.
        :param db_config: Dictionary containing host, dbname, user, password, port.
        """
        self.db_config = db_config
        self._init_db()

    def _get_connection(self):
        return psycopg2.connect(**self.db_config)

    def _init_db(self):
        """Ensures table and indexes are created on startup."""
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS priority_queue (
                        item_id VARCHAR(255) PRIMARY KEY,
                        payload TEXT,
                        priority INT NOT NULL,
                        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                    );
                    CREATE INDEX IF NOT EXISTS idx_pq_priority_asc 
                        ON priority_queue (priority ASC, created_at ASC);
                    CREATE INDEX IF NOT EXISTS idx_pq_priority_desc 
                        ON priority_queue (priority DESC, created_at ASC);
                """)
            conn.commit()

    def insert(self, item_id: str, payload: str, priority: int) -> bool:
        """Inserts a new item with a priority into the queue."""
        query = """
            INSERT INTO priority_queue (item_id, payload, priority)
            VALUES (%s, %s, %s)
            ON CONFLICT (item_id) DO NOTHING;
        """
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (item_id, payload, priority))
                inserted = cur.rowcount > 0
            conn.commit()
        return inserted

    def extract_min(self) -> Optional[Tuple[str, str, int]]:
        """Extracts and removes the item with the lowest priority value (FIFO tie-breaker)."""
        select_query = """
            SELECT item_id, payload, priority 
            FROM priority_queue
            ORDER BY priority ASC, created_at ASC
            LIMIT 1
            FOR UPDATE SKIP LOCKED;
        """
        delete_query = "DELETE FROM priority_queue WHERE item_id = %s;"
        
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(select_query)
                row = cur.fetchone()
                if row:
                    cur.execute(delete_query, (row[0],))
                    conn.commit()
                    return row
            conn.commit()
        return None

    def extract_max(self) -> Optional[Tuple[str, str, int]]:
        """Extracts and removes the item with the highest priority value (FIFO tie-breaker)."""
        select_query = """
            SELECT item_id, payload, priority 
            FROM priority_queue
            ORDER BY priority DESC, created_at ASC
            LIMIT 1
            FOR UPDATE SKIP LOCKED;
        """
        delete_query = "DELETE FROM priority_queue WHERE item_id = %s;"
        
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(select_query)
                row = cur.fetchone()
                if row:
                    cur.execute(delete_query, (row[0],))
                    conn.commit()
                    return row
            conn.commit()
        return None

    def peek(self, mode: str = "min") -> Optional[Tuple[str, str, int]]:
        """Returns the item with min or max priority without removing it."""
        order = "ASC" if mode.lower() == "min" else "DESC"
        query = f"""
            SELECT item_id, payload, priority 
            FROM priority_queue
            ORDER BY priority {order}, created_at ASC
            LIMIT 1;
        """
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query)
                return cur.fetchone()

    def update(self, item_id: str, new_priority: int) -> bool:
        """Updates the priority of an existing item by its item_id."""
        query = "UPDATE priority_queue SET priority = %s WHERE item_id = %s;"
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (new_priority, item_id))
                updated = cur.rowcount > 0
            conn.commit()
        return updated

    def delete(self, item_id: str) -> bool:
        """Deletes an item by its item_id."""
        query = "DELETE FROM priority_queue WHERE item_id = %s;"
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, item_id)
                deleted = cur.rowcount > 0
            conn.commit()
        return deleted

    def is_empty(self) -> bool:
        """Checks if the priority queue is empty."""
        query = "SELECT 1 FROM priority_queue LIMIT 1;"
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query)
                return cur.fetchone() is None
