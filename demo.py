"""Start a local job server and run the fixed-operation C++ worker."""

import argparse
import json
import subprocess
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock, Thread


FIXTURE = Path(__file__).with_name("fixtures") / "sample.txt"
JOB_ID = "sample-lines"


class JobHandler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def send_json(self, status, value):
        body = json.dumps(value).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/job":
            self.send_json(200, {"id": JOB_ID, "operation": self.server.operation})
        else:
            self.send_json(404, {"error": "unknown route"})

    def do_POST(self):
        if self.path != "/result":
            self.send_json(404, {"error": "unknown route"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 256:
                raise ValueError("unsupported length")
            result = json.loads(self.rfile.read(length))
        except (ValueError, UnicodeError):
            self.send_json(400, {"error": "invalid result body"})
            return
        if (not isinstance(result, dict) or set(result) != {"id", "line_count"}
                or result["id"] != JOB_ID or type(result["line_count"]) is not int
                or result["line_count"] < 0):
            self.send_json(400, {"error": "invalid demo result"})
            return
        with self.server.result_lock:
            if self.server.result is None:
                self.server.result = result
                status, response = 200, {"status": "accepted"}
            elif self.server.result == result:
                status, response = 200, {"status": "already_recorded"}
            else:
                status, response = 409, {"error": "conflicting result"}
        self.send_json(status, response)


@contextmanager
def local_server(operation="count_lines"):
    with ThreadingHTTPServer(("127.0.0.1", 0), JobHandler) as server:
        server.operation = operation
        server.result = None
        server.result_lock = Lock()
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join()


def run_worker(executable, port):
    return subprocess.run(
        [str(executable.resolve()), str(port), str(FIXTURE.resolve())],
        capture_output=True, text=True, timeout=8, check=False,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", type=Path, required=True)
    args = parser.parse_args()
    with local_server() as server:
        print("Local server ready on 127.0.0.1", flush=True)
        print(f"Job {JOB_ID}: count lines in fixtures/sample.txt", flush=True)
        for label in ("First delivery", "Repeat delivery"):
            run = run_worker(args.worker, server.server_port)
            if run.returncode:
                parser.exit(1, run.stderr)
            print(f"{label}: {run.stdout.strip()}", flush=True)


if __name__ == "__main__":
    main()
