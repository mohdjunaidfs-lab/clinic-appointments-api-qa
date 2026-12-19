"""Fictional clinic API. In-memory, loopback only, not a production service."""
import argparse
import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

class ClinicAPI(BaseHTTPRequestHandler):
    def reply(self, status, result):
        body = json.dumps(result).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def error(self, status, code, **details):
        self.reply(status, {"error": code, **details})

    def log_message(self, *args):
        pass

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/appointments":
            return self.reply(200, {"appointments": list(self.server.records.values())})
        if path.startswith("/appointments/"):
            record = self.server.records.get(path.removeprefix("/appointments/"))
            if record is not None:
                return self.reply(200, record)
        self.error(404, "not_found")

    def do_POST(self):
        if urlsplit(self.path).path != "/appointments":
            return self.error(404, "not_found")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 4096:
                return self.error(400, "invalid_body")
            data = json.loads(self.rfile.read(length))
        except (ValueError, UnicodeError):
            return self.error(400, "invalid_json")
        if not isinstance(data, dict):
            return self.error(400, "invalid_body")
        for field in ("patient_id", "slot"):
            value = data.get(field)
            if not isinstance(value, str) or not value.strip():
                return self.error(400, "required_field", field=field)
        patient, slot = data["patient_id"], data["slot"]
        try:
            parsed = datetime.strptime(slot, "%Y-%m-%dT%H:%M")
            if parsed.strftime("%Y-%m-%dT%H:%M") != slot:
                raise ValueError
        except ValueError:
            return self.error(400, "invalid_slot", field="slot")
        if any(r["slot"] == slot for r in self.server.records.values()):
            return self.error(409, "slot_unavailable")
        ident = f"APT-{self.server.next_id:03}"
        self.server.next_id += 1
        record = {"id": ident, "patient_id": patient, "slot": slot, "status": "scheduled"}
        self.server.records[ident] = record
        self.reply(201, record)

    def do_DELETE(self):
        path = urlsplit(self.path).path
        ident = path.removeprefix("/appointments/")
        if not path.startswith("/appointments/") or ident not in self.server.records:
            return self.error(404, "not_found")
        del self.server.records[ident]
        self.reply(200, {"id": ident, "status": "cancelled"})

def make_server(port=8765):
    server = HTTPServer(("127.0.0.1", port), ClinicAPI)
    server.records = {}
    server.next_id = 1
    return server

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--port", type=int, default=8765)
    with make_server(cli.parse_args().port) as server:
        print(f"Mock API: http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
