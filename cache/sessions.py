import time

# Active upload sessions keyed by telegram_user_id.
# Each entry includes a "_created_at" timestamp for TTL eviction.
upload_sessions: dict = {}