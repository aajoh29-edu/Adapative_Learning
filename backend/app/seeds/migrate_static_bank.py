"""Refresh the demo curriculum and its reusable question bank."""
import json

from app.db import SessionLocal
from app.seeds.demo import seed_demo


def main() -> int:
    with SessionLocal() as session:
        print(json.dumps(seed_demo(session), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
