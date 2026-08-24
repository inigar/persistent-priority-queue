CREATE TABLE IF NOT EXISTS priority_queue (
    item_id VARCHAR(255) PRIMARY KEY,
    payload TEXT,
    priority INT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- B-Tree indexes enable efficient min/max lookups
CREATE INDEX IF NOT EXISTS idx_pq_priority_asc ON priority_queue (priority ASC, created_at ASC);
CREATE INDEX IF NOT EXISTS idx_pq_priority_desc ON priority_queue (priority DESC, created_at ASC);
