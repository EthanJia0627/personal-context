#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from context_common import redact_text, sha256_bytes, utc_now


def main() -> None:
    parser = argparse.ArgumentParser(description="Redact a text/session file using personal-context secret patterns.")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--manifest", type=Path)
    args = parser.parse_args()

    raw = args.input.read_text(encoding="utf-8", errors="ignore")
    redacted, counts = redact_text(raw)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(redacted, encoding="utf-8")

    if args.manifest:
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        args.manifest.write_text(
            json.dumps(
                {
                    "created_at": utc_now(),
                    "source": str(args.input),
                    "output": str(args.output),
                    "redacted_sha256": sha256_bytes(redacted.encode("utf-8")),
                    "redactions": counts,
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    print(f"Redacted {args.input} -> {args.output}")


if __name__ == "__main__":
    main()
