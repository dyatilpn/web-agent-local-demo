import json
import socket
import sys
import unittest
from pathlib import Path

from demo import FIXTURE, JOB_ID, local_server, run_worker


class LocalDemoTests(unittest.TestCase):
    def test_delivery_and_idempotent_repeat(self):
        reference = len(FIXTURE.read_text(encoding="utf-8").splitlines())
        with local_server() as server:
            for status in ("accepted", "already_recorded"):
                run = run_worker(WORKER, server.server_port)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertEqual(json.loads(run.stdout), {
                    "id": JOB_ID, "line_count": reference, "status": status,
                })
            self.assertEqual(server.result, {"id": JOB_ID, "line_count": reference})

    def test_unknown_operation_produces_no_result(self):
        with local_server(operation="unknown") as server:
            run = run_worker(WORKER, server.server_port)
            self.assertNotEqual(run.returncode, 0)
            self.assertEqual(run.stderr.strip(), "Unsupported demo job")
            self.assertIsNone(server.result)

    def test_unavailable_server(self):
        with socket.socket() as reserved_port:
            reserved_port.bind(("127.0.0.1", 0))
            run = run_worker(WORKER, reserved_port.getsockname()[1])
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("unavailable", run.stderr)


if __name__ == "__main__":
    WORKER = Path(sys.argv.pop(1))
    unittest.main()
