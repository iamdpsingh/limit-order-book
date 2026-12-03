import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from demo_support import prepare


def main():
    with tempfile.TemporaryDirectory(prefix="book-smoke-") as directory:
        root = Path(directory)
        request = prepare(root)

        def call(value, expected=0):
            path = root / "request.json"
            path.write_text(json.dumps(value))
            result = subprocess.run(  # noqa: S603 — fixed installed CLI, no shell
                [str(Path(sys.executable).parent / "limit-order-book"), "run", "--file", str(path)],
                env=os.environ.copy(),
                capture_output=True,
                text=True,
                timeout=30,
            )  # noqa: S603 — fixed installed CLI, synthetic temporary input, no shell
            assert result.returncode == expected, result.stderr
            return json.loads(result.stdout)["result"] if expected == 0 else result.stderr

        result = call(request)
        assert result["result"]["config"]["symbol"] == "SYN"
        order = {
            "id": "new",
            "action": "new",
            "order": {
                "order_id": "a",
                "owner": "synthetic",
                "side": "buy",
                "price_ticks": 99,
                "quantity_lots": 5,
            },
        }
        call(order)
        assert call(order)["duplicate"]
        call({"id": "reduce", "action": "reduce", "order_id": "a", "remaining_lots": 2})
        assert call({"action": "snapshot"})["levels"]["bids"][0]["quantity_lots"] == 2
        error = call({"private_secret": "must-not-leak"}, 2)
        assert "must-not-leak" not in error
    print(
        "PASS: component 42 actual CLI, independent expected values, deterministic restart/retry or stateless reproduction and redacted invalid input"
    )


if __name__ == "__main__":
    main()
