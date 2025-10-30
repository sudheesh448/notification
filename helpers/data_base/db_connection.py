import os
import redis
from sqlalchemy import create_engine, event,text
from sqlalchemy.orm import sessionmaker, Session
from helpers.redis.redis_clients import db_metrics_redis_client
from helpers.env_variables import (
                                ENABLE_DB_METRICS,
                                DB_HOST,
                                DB_NAME,
                                DB_PORT,
                                DB_USER,
                                DB_PASSWORD,
                                DB_CONNECTION_LIMIT,
                                ENABLE_DB_CONN_TERMINATE,
                                )


# ------------------ Logging ------------------

"""
Enable these logs for more detailed db logs in terminal
"""
# logging.basicConfig()
# logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)
# logging.getLogger("sqlalchemy.pool").setLevel(logging.DEBUG)

# ------------------ Redis Setup ------------------
redis_client = db_metrics_redis_client
REDIS_METRICS_KEY = "LOG_MANAGER:db-connection-metrics"

# ------------------ Color Codes ------------------
COLOR_GREEN = "\033[92m"
COLOR_YELLOW = "\033[93m"
COLOR_RED = "\033[91m"
COLOR_BLUE = "\033[94m"
COLOR_MAGENTA = "\033[95m"
COLOR_CYAN = "\033[96m"
COLOR_RESET = "\033[0m"


# ------------------ DB Connection Pool Configuration ------------------
POOL_USAGE_PERCENT = 0.9  # Use 90% of allowed connections

target_connections = int(DB_CONNECTION_LIMIT * POOL_USAGE_PERCENT)
pool_size = int(target_connections * 0.7)  # 70% base pool
max_overflow = target_connections - pool_size  # 30% overflow

# ------------------ Idle Threshold Configuration ------------------
active_reservation = int(target_connections * 0.5)
threshold_for_idle_db_connection = target_connections - active_reservation
MIN_IDLE_THRESHOLD = 10
threshold_for_idle_db_connection = max(threshold_for_idle_db_connection, MIN_IDLE_THRESHOLD)

# Keep latest X% of idle connections to avoid abrupt disconnection
safe_retention_ratio = 0.15  # Keep 15% of total target connections
min_to_keep = max(int(target_connections * safe_retention_ratio),10)


# Print configuration info
print(f"{COLOR_MAGENTA}DB Pool Configuration:{COLOR_RESET}")
print(f"{COLOR_CYAN}POSTGRES_CONN_LIMIT: {DB_CONNECTION_LIMIT}{COLOR_RESET}")
print(f"{COLOR_CYAN}POOL_USAGE_PERCENT: {POOL_USAGE_PERCENT}{COLOR_RESET}")
print(f"{COLOR_CYAN}target_connections: {target_connections}{COLOR_RESET}")
print(f"{COLOR_CYAN}pool_size: {pool_size}{COLOR_RESET}")
print(f"{COLOR_CYAN}max_overflow: {max_overflow}{COLOR_RESET}")
print(f"{COLOR_CYAN}threshold_for_idle_db_connection: {threshold_for_idle_db_connection}{COLOR_RESET}")



# ------------------ Debug Toggles ------------------

ENABLE_DB_LOG_PRINT = False


# ------------------ Redis Setup ------------------
redis_client = db_metrics_redis_client
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


# ------------------ SQLAlchemy Engine Setup ------------------
"""
Initializes the SQLAlchemy engine and session factory.

This engine connects to the PostgreSQL database using the given DATABASE_URL.

Engine Configuration:
- pool_size (500): Maximum number of persistent connections maintained in the pool.
- max_overflow (600): Number of additional connections allowed beyond the pool_size during spikes.
- pool_timeout (600): Time (in seconds) a connection request waits before throwing a timeout error if the pool is exhausted.
- pool_recycle (600): Time (in seconds) after which a connection is recycled to prevent stale or dropped connections.
- pool_pre_ping (True): Checks connection health before using it from the pool to avoid errors from dead connections.
- echo = showing logs

SessionLocal:
- A SQLAlchemy session factory bound to the above engine.
- autocommit=False: Transactions must be committed manually.
- autoflush=False: Prevents automatic flush of pending changes to the database.

Returns:
    A configured SQLAlchemy engine and sessionmaker instance for database access.
"""
engine = create_engine(
    DATABASE_URL,
    pool_size=pool_size,         # Base number of connections kept open
    max_overflow=max_overflow,      # Can grow up to pool_size+max_overflow
    pool_timeout=30,      # Wait max 30s for a free connection
    pool_recycle=600,     # Recycle every 10 minutes
    pool_pre_ping=True,
    echo=False
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db() -> Session:
    return SessionLocal()



# ------------------ Connection Pool Event Handlers ------------------
"""
If db metrics is enabled - db connection metrics will be available in DB 2 of connected redis.
"""

@event.listens_for(engine, "connect")
def handle_connect(dbapi_connection, connection_record) -> None:
    log_and_metric("[DB EVENT] New connection created.", COLOR_GREEN, "connections_created_total")

@event.listens_for(engine, "checkout")
def handle_checkout(dbapi_connection, connection_record, connection_proxy) -> None:
    log_and_metric("[DB EVENT] Connection checked out from pool.", COLOR_BLUE, "connections_checked_out_total")
    calculate_equilibrium_deviation()

@event.listens_for(engine, "checkin")
def handle_checkin(dbapi_connection, connection_record) -> None:
    log_and_metric("[DB EVENT] Connection returned to pool (checked in).", COLOR_YELLOW, "connections_checked_in_total")
    calculate_equilibrium_deviation()

@event.listens_for(engine, "invalidate")
def handle_invalidate(dbapi_connection, connection_record, exception) -> None:
    log_and_metric("[DB EVENT] Connection forcibly invalidated!", COLOR_RED, "connections_forcibly_removed_total")

@event.listens_for(engine.pool, "first_connect")
def handle_first_connect(dbapi_connection, connection_record) -> None:
    log_and_metric("[DB EVENT] First pool connection established.", COLOR_MAGENTA, "initial_connection_to_pool_total")

@event.listens_for(engine, "engine_connect")
def handle_engine_connect(connection, branch) -> None:
    log_and_metric(f"[DB EVENT] Logical SQLAlchemy connection (engine_connect). Is branch: {branch}", COLOR_CYAN)

@event.listens_for(engine.pool, "close")
def handle_close(dbapi_connection, connection_record) -> None:
    log_and_metric("[DB EVENT] DBAPI connection closed and removed from pool.", COLOR_MAGENTA, "connections_closed_total")

@event.listens_for(engine.pool, "reset")
def handle_reset(dbapi_connection, connection_record) -> None:
    log_and_metric("[DB EVENT] Connection state reset before returning to pool.", COLOR_BLUE, "connections_returned_to_pool")

@event.listens_for(engine.pool, "soft_invalidate")
def handle_soft_invalidate(dbapi_connection, connection_record, exception) -> None:
    log_and_metric("[DB EVENT] Soft invalidate triggered on connection.", COLOR_RED, "connections_softly_removed_total")



def log_and_metric(message: str, color: str, metric_field: str = None) -> None:
    """
    Print log (if enabled) and update Redis metric (if enabled).
    """
    if ENABLE_DB_LOG_PRINT and ENABLE_DB_METRICS:
        print(f"{color}{message}{COLOR_RESET}")
    if ENABLE_DB_METRICS and metric_field:
        try:
            redis_client.hincrby(REDIS_METRICS_KEY, metric_field, 1)
        except redis.RedisError as e:
            print(f"{COLOR_RED}[REDIS ERROR] Failed to update '{metric_field}': {e}{COLOR_RESET}")


def track_all_postgres_connections() -> None:
    """
    Tracks and logs all PostgreSQL connections (including current one),
    grouped by their connection state (active, idle, etc.), and saves the counts in Redis.

    It also tracks total number of connections.
    """
    if ENABLE_DB_METRICS:
        try:
            with engine.connect() as conn:
                state_counts = {}

                # Query connection states
                connection_states = [
                    "active",
                    "idle",
                    "idle in transaction",
                    "idle in transaction (aborted)",
                    "fastpath function call",
                    "disabled",
                    None
                ]

                for state in connection_states:
                    if state is None:
                        result = conn.execute(text("""
                            SELECT COUNT(*) FROM pg_stat_activity
                            WHERE state IS NULL;
                        """))
                        state_counts["unknown"] = result.scalar()
                    else:
                        result = conn.execute(text("""
                            SELECT COUNT(*) FROM pg_stat_activity
                            WHERE state = :state;
                        """), {"state": state})
                        state_counts[state] = result.scalar()

                # Get total connections (including current one)
                total_result = conn.execute(text("SELECT COUNT(*) FROM pg_stat_activity;"))
                state_counts["total"] = total_result.scalar()

                # Print connection state counts
                if ENABLE_DB_LOG_PRINT:
                    print(f"{COLOR_YELLOW}--- PostgreSQL Connection States ---{COLOR_RESET}")
                for state, count in state_counts.items():
                    print(f"{COLOR_YELLOW}- {state}: {count}{COLOR_RESET}")

                # Save all counts to Redis
                redis_client.hset(
                    REDIS_METRICS_KEY,
                    mapping={
                        "total connected": state_counts.get("total", 0),
                        "active connections": state_counts.get("active", 0),
                        "idle connections": state_counts.get("idle", 0),
                        "idle_in_transaction connections": state_counts.get("idle in transaction", 0),
                        "idle_in_transaction_aborted connections": state_counts.get("idle in transaction (aborted)", 0),
                        "fastpath_function_call connections": state_counts.get("fastpath function call", 0),
                        "disabled connections": state_counts.get("disabled", 0),
                        "unknown connections": state_counts.get("unknown", 0),
                    }
                )

        except Exception as e:
            print(f"{COLOR_RED}[ERROR] Failed to track PostgreSQL connections: {e}{COLOR_RESET}")


def terminate_idle_connections() -> None:
    """
    Terminates PostgreSQL connections that are in 'idle' 'idle in transaction' or
    'idle in transaction (aborted)' states, keeping only the 10 most recent ones.

    Ensures each connection is not in an active state at the time of termination.
    Skips the current backend session.
    """
    if ENABLE_DB_CONN_TERMINATE:
        try:
            with engine.connect() as conn:
                # Step 1: Get all 'idle in transaction' and 'idle in transaction (aborted)' connections (excluding self)
                result = conn.execute(text("""
                    SELECT pid
                    FROM pg_stat_activity
                    WHERE state IN (
                        'idle in transaction',
                        'idle in transaction (aborted)'
                    )
                    AND pid <> pg_backend_pid()
                    ORDER BY backend_start DESC
                """))

                idle_txn_pids = [row[0] for row in result]
                idle_result = conn.execute(text("""
                    SELECT pid
                    FROM pg_stat_activity
                    WHERE state = 'idle'
                    AND pid <> pg_backend_pid()
                    ORDER BY backend_start DESC
                """))
                

                idle_pids = [row[0] for row in idle_result]
                total_idle = len(idle_pids)

                total_idle_txn = len(idle_txn_pids) +total_idle

                print(f"{COLOR_YELLOW}Total idle - in transaction connections: {len(idle_txn_pids)} {COLOR_RESET}")
                print(f"{COLOR_YELLOW}Total idle connections: {total_idle} {COLOR_RESET}")
                print(f"{COLOR_YELLOW}Total idle connections: {total_idle_txn} {COLOR_RESET}")

                # Step 2: Keep latest 10, terminate the rest
                if total_idle_txn > threshold_for_idle_db_connection:
                    pids_to_terminate = idle_txn_pids[min_to_keep:]

                    # Step 3: Terminate only if still idle-in-txn or aborted
                    termination_result = conn.execute(
                        text("""
                            SELECT pg_terminate_backend(pid)
                            FROM pg_stat_activity
                            WHERE pid = ANY(:pids)
                            AND state IN (
                                'idle in transaction',
                                'idle in transaction (aborted)'
                            )
                        """),
                        {"pids": pids_to_terminate}
                    )

                    termination_result_idle = conn.execute(
                            text("""
                                SELECT pg_terminate_backend(pid)
                                FROM pg_stat_activity
                                WHERE state = 'idle'
                                AND pid <> pg_backend_pid()
                            """)
                        )

                    print(f"{COLOR_RED}Terminated {termination_result.rowcount} idle-in-transaction connection(s).{COLOR_RESET}")
                    print(f"{COLOR_RED}Terminated {termination_result_idle.rowcount} 'idle' connection(s).{COLOR_RESET}")
                else:
                    print(f"{COLOR_RESET}Idle-transaction connections are within limit. No termination needed.{COLOR_RESET}")

        except Exception as e:
            print(f"{COLOR_RED}[ERROR] Failed to terminate idle-transaction connections: {e}{COLOR_RESET}")



def reset_db_metrics() -> None:
    """
    Resets all Redis DB metrics fields to their default value (0).
    Also sets the 'db_metrics_enabled' field to reflect the ENABLE_DB_METRICS toggle as a string ("true"/"false").
    """
    try:
        reset_fields = {
            "total connected": 0,
            "active connections": 0,
            "idle connections": 0,
            "idle_in_transaction connections": 0,
            "connections_checked_out_total": 0,
            "connections_returned_to_pool": 0,
            "connections_checked_in_total": 0,
            "connection_equilibrium_deviation":0,
            "connections_created_total": 0,
            "connections_forcibly_removed_total": 0,
            "connections_closed_total": 0,
            "connections_softly_removed_total": 0,
            "initial_connection_to_pool_total": 0,
            "idle_in_transaction_aborted connections": 0,
            "fastpath_function_call connections": 0,
            "disabled connections": 0,
            "unknown connections": 0,
            "db_metrics_enabled": "true" if ENABLE_DB_METRICS else "false",
        }

        redis_client.hset(REDIS_METRICS_KEY, mapping=reset_fields)

        if ENABLE_DB_LOG_PRINT:
            print(f"{COLOR_CYAN}[INFO] DB metrics fields reset to default.{COLOR_RESET}")

    except redis.RedisError as e:
        print(f"{COLOR_RED}[REDIS ERROR] Failed to reset DB metrics: {e}{COLOR_RESET}")



def calculate_equilibrium_deviation() -> None:
    """
    Calculates deviation from connection equilibrium.

    Compares connections checked out vs. returned (checked-in).
    A non-zero deviation may indicate a leak or unreturned connections.

    Saves the deviation to Redis field: 'connection_equilibrium_deviation'.
    """
    try:
        checked_out = int(redis_client.hget(REDIS_METRICS_KEY, "connections_checked_out_total") or 0)
        checked_in = int(redis_client.hget(REDIS_METRICS_KEY, "connections_checked_in_total") or 0)

        deviation = checked_out - checked_in

        redis_client.hset(REDIS_METRICS_KEY, "connection_equilibrium_deviation", deviation)

        if ENABLE_DB_LOG_PRINT:
            print(
                f"{COLOR_MAGENTA}[INFO] Equilibrium deviation = checked_out({checked_out}) - "
                f"returns({checked_in}) = {deviation}{COLOR_RESET}"
            )

    except redis.RedisError as e:
        if ENABLE_DB_LOG_PRINT:
            print(f"{COLOR_RED}[REDIS ERROR] Failed to calculate equilibrium deviation: {e}{COLOR_RESET}")
