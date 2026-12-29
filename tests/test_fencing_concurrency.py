"""
Concurrency & Fencing Token Tests for RailSync (backend/locking.py).

Verifies:
1. Monotonically increasing fencing tokens across allocations.
2. Overlapping KM bounds on the same section/track are rejected.
3. Non-overlapping KM bounds on the same track are allowed concurrently.
4. Same-event re-acquisition is idempotent (returns the same token).
5. Release frees the segment for a subsequent worker with a higher token.
6. Multi-threaded contention test verifying mutual exclusion (single winner).

Run:
    pytest tests/test_fencing_concurrency.py -v
"""

import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.locking import FencingTokenManager, _MEMORY_LOCKS  # noqa: E402


def _reset_locks() -> None:
    _MEMORY_LOCKS.clear()


def test_monotonic_fencing_tokens():
    _reset_locks()
    mgr = FencingTokenManager()

    ok1, tok1, err1 = mgr.acquire_track_lock("EVT-1", "NGP", "UP-1", 10.0, 20.0)
    ok2, tok2, err2 = mgr.acquire_track_lock("EVT-2", "NGP", "UP-1", 25.0, 35.0)

    assert ok1 is True and err1 is None
    assert ok2 is True and err2 is None
    assert tok1 is not None and tok2 is not None
    assert tok2 > tok1, f"Expected strictly increasing tokens, got {tok1} -> {tok2}"


def test_overlapping_segment_rejected():
    _reset_locks()
    mgr = FencingTokenManager()

    ok1, tok1, _ = mgr.acquire_track_lock("EVT-1", "NGP", "DN-1", 100.0, 120.0)
    ok2, tok2, err2 = mgr.acquire_track_lock("EVT-2", "NGP", "DN-1", 115.0, 130.0)

    assert ok1 is True and tok1 is not None
    assert ok2 is False and tok2 is None
    assert err2 is not None and "Track Block Conflict" in err2


def test_same_event_reacquire_is_idempotent():
    _reset_locks()
    mgr = FencingTokenManager()

    ok1, tok1, _ = mgr.acquire_track_lock("EVT-SAME", "NGP", "UP-2", 5.0, 15.0)
    ok2, tok2, err2 = mgr.acquire_track_lock("EVT-SAME", "NGP", "UP-2", 5.0, 15.0)

    assert ok1 is True and ok2 is True and err2 is None
    assert tok1 == tok2


def test_release_allows_new_worker_with_higher_token():
    _reset_locks()
    mgr = FencingTokenManager()

    ok1, tok1, _ = mgr.acquire_track_lock("EVT-OLD", "NGP", "UP-3", 50.0, 60.0)
    assert ok1 is True and tok1 is not None

    assert mgr.release_track_lock("EVT-OLD") is True
    assert mgr.release_track_lock("EVT-OLD") is False

    ok2, tok2, err2 = mgr.acquire_track_lock("EVT-NEW", "NGP", "UP-3", 50.0, 60.0)
    assert ok2 is True and err2 is None
    assert tok2 is not None and tok2 > tok1


def test_concurrent_workers_single_winner():
    """
    Spawns multiple threads contending simultaneously for the exact same
    track segment. Exactly one worker should win the allocation.
    """
    _reset_locks()
    mgr = FencingTokenManager()
    barrier = threading.Barrier(8)

    def worker(idx: int):
        barrier.wait()
        return mgr.acquire_track_lock(f"EVT-RACE-{idx}", "NGP", "MAIN-1", 200.0, 210.0)

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(worker, range(8)))

    winners = [r for r in results if r[0] is True]
    assert len(winners) == 1, f"Expected 1 winner, got {len(winners)}: {winners}"
