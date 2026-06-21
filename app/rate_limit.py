from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from decouple import config

MAX_REQUESTS = config("RATE_LIMIT_REQUESTS", default=5, cast=int)
WINDOW_SECONDS = config("RATE_LIMIT_WINDOW", default=60, cast=int)

login_requests = defaultdict(deque)



def is_rate_limited(ip: str) -> bool:
    now = datetime.now(timezone.utc)
    window_start = now - timedelta(seconds=WINDOW_SECONDS)

    q = login_requests[ip]

    while q and q[0] < window_start:
        q.popleft()

    if len(q) >= MAX_REQUESTS:
        return True

    q.append(now)
    return False
