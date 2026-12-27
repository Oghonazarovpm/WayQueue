# WayQueue

[![PyPI version](https://img.shields.io/pypi/v/wayqueue)](https://pypi.org/project/wayqueue/) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/Oghonazarovpm/WayQueue/blob/main/LICENSE) [![Tests](https://github.com/Oghonazarovpm/WayQueue/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Oghonazarovpm/WayQueue/actions/workflows/ci.yml)

Schedule reminders in a local SQLite file with Python 3.9+ and no runtime dependencies.
Useful for small bots and teaching background jobs on one machine.

## Installation

Install from [PyPI](https://pypi.org/project/wayqueue/) using Python 3.9 or later:

```bash
pip install wayqueue
```

For a local checkout, run `python -m pip install .`.

## Try it

Run this example twice using the same database. Only the first run prints the reminder.

```python
import time
from wayqueue import Queue

with Queue("reminders.db") as q:
    q.add("lesson-42", "Class starts soon", time.time())
    job = q.claim(lease=60)
    if job:
        print(job["body"])
        if not q.finish(job):
            print("Another worker reclaimed this job")
```

## Worker contract

- `add(key, body, due)` stores a string payload. Use a unique nonempty string per occurrence and Unix seconds. Duplicate keys return False, even after completion.
- `claim(lease=60)` returns the earliest due job or None. The result contains id, body, attempts and token. Use one connection per thread and poll from your own loop.
- `finish(job)` acknowledges delivery. On failure call `q.finish(job, retry_at=time.time()+120)`. Both return False if another worker has reclaimed or completed the job.
- A crash leaves the job eligible after the lease expires. A crash after delivery may produce duplicates. Make handlers idempotent and choose a lease longer than normal processing time.

SQLite serializes writes. Use local storage. Completed records remain in the file, so avoid sensitive bodies and plan retention. There is no retry limit or built-in scheduler.

## Recurring reminder keys

WayQueue stores individual occurrences; your scheduler creates each one. Include a stable reminder ID and the occurrence date in the key, so a scheduler restarted on the same day cannot enqueue that occurrence twice.

```python
from datetime import datetime, timezone
from wayqueue import Queue

first = datetime(2030, 1, 1, 9, tzinfo=timezone.utc)
second = datetime(2030, 1, 2, 9, tzinfo=timezone.utc)

with Queue(":memory:") as q:
    for occurrence in (first, second):
        key = "daily-class/" + occurrence.date().isoformat()
        assert q.add(key, "Class starts soon", occurrence.timestamp())

    assert not q.add("daily-class/2030-01-01", "Class starts soon", first.timestamp())
    job = q.claim(now=first.timestamp())
    assert job["body"] == "Class starts soon"
    assert q.finish(job)
    assert not q.add("daily-class/2030-01-01", "Class starts soon", first.timestamp())
    assert q.claim(now=first.timestamp()) is None
    job = q.claim(now=second.timestamp())
    assert job["body"] == "Class starts soon"
    assert q.finish(job)
```

This example chooses 09:00 UTC every day. For a local daily reminder, choose the intended timezone and construct each day's timezone-aware datetime before converting to Unix seconds; derive the key from the date in that same timezone, not the machine's local clock. If the schedule permits multiple occurrences per day, include their time or another stable occurrence ID too.

Completed keys remain reserved to prevent a replay of an already delivered occurrence. Use a new key for the following day rather than trying to reuse the completed key. This prevents repeated scheduling, not duplicate delivery after a worker crash.

## Managing jobs in 0.2.0

Existing 0.1.0 files need no migration. All times are absolute Unix seconds except the lease duration.

```python
from wayqueue import Queue

with Queue(":memory:") as q:
    q.add("class", "Class begins", 100)
    q.add("draft", "Unused", 100)
    q.cancel("draft")
    q.reschedule("class", 120)
    job = q.claim(now=120, lease=30)
    q.extend(job, until=180, now=140)
    print(q.stats(now=150))  # ready=0, scheduled=0, leased=1, closed=1
    q.finish(job)
```

- `cancel(key)` permanently closes a waiting job. Its key stays reserved.
- `reschedule(key, due)` moves a waiting job, including a pending retry. It preserves payload and attempts.
- Both return False for missing, closed or claimed jobs. Even after expiry a claim token protects the job until it is reclaimed or released by its owner.
- `extend(job, until)` returns True only for the current, unexpired claim and a strictly later deadline. If it fails, check ownership before doing more work.
- `stats()` scans the queue in one query. Ready includes expired claims. Scheduled counts future unclaimed work. Leased counts live claims. Closed includes completions and cancellations. Avoid polling large queues frequently.

## Examples

- [Telegram](https://github.com/Oghonazarovpm/WayQueue/blob/main/examples/telegram.py) sends one real message with BOT_TOKEN and CHAT_ID from the environment. Run again to process a due retry.
- [Django](https://github.com/Oghonazarovpm/WayQueue/blob/main/examples/django_reminders.py) goes in an installed app's management/commands directory with package initializers. Set WAYQUEUE_PATH in settings to a writable database path. Run `python manage.py django_reminders --demo`.

## Contributing

[Contributor guide](https://github.com/Oghonazarovpm/WayQueue/blob/main/CONTRIBUTING.md) · [Roadmap](https://github.com/Oghonazarovpm/WayQueue/blob/main/docs/roadmap.md) · [Практикум на русском](https://github.com/Oghonazarovpm/WayQueue/blob/main/docs/workshop-ru.md)


Run `python -m unittest -v`. Include a regression test for fixes. Report issues with Python and SQLite versions and a minimal example without credentials or user data.

Distributed under the [MIT License](https://github.com/Oghonazarovpm/WayQueue/blob/main/LICENSE).
