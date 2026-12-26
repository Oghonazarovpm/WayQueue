"""Demonstrate a retry in a temporary SQLite database, without sleeping."""
from pathlib import Path
from tempfile import TemporaryDirectory

from wayqueue import Queue


def main():
    with TemporaryDirectory() as directory:
        with Queue(Path(directory) / "reminders.sqlite") as q:
            q.add("lesson-42", "Class starts soon", 10)
            first = q.claim(now=10)
            if first is None:
                raise RuntimeError("Expected the first attempt")
            print(f"t=10: attempt {first['attempts']}: simulated failure")
            # Release the claim and schedule another attempt at time 30.
            if not q.finish(first, retry_at=30):
                raise RuntimeError("Could not schedule the retry")

            if q.claim(now=29) is not None:
                raise RuntimeError("Retry became ready too early")
            print("t=29: no job ready")

            second = q.claim(now=30)
            if second is None:
                raise RuntimeError("Expected the retry")
            if not q.finish(second):
                raise RuntimeError("Could not complete the retry")
            print(f"t=30: attempt {second['attempts']}: simulated success: {second['body']}")

            if q.claim(now=31) is not None:
                raise RuntimeError("Completed job was claimed again")
            print("t=31: no job ready")


if __name__ == "__main__":
    main()
