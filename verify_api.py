"""Independent HTTP check. Uses an ephemeral loopback port; no extra modules."""
import json
import threading
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from mock_api import make_server

def check():
    with make_server(0) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}/appointments"
        def call(method, suffix="", data=None):
            body = None if data is None else json.dumps(data).encode()
            req = Request(base + suffix, data=body, method=method,
                          headers={"Content-Type": "application/json"})
            try:
                res = urlopen(req, timeout=3)
            except HTTPError as e:
                res = e
            with res:
                assert res.headers.get_content_type() == "application/json"
                return res.code, json.load(res)
        try:
            valid = {"patient_id": "SYN-1001", "slot": "2030-06-15T09:00"}
            assert call("GET") == (200, {"appointments": []})
            print("PASS API-01 list")
            status, booking = call("POST", data=valid)
            assert status == 201 and booking["status"] == "scheduled"
            assert {k: booking[k] for k in valid} == valid
            ident = booking["id"]
            assert ident.startswith("APT-")
            print("PASS API-02 create")
            assert call("GET", "/" + ident) == (200, booking)
            print("PASS API-03 retrieve")
            assert call("POST", data={"slot": "2030-06-15T11:00"}) == (
                400, {"error": "required_field", "field": "patient_id"})
            print("PASS API-04 missing patient ID")
            assert call("POST", data={**valid, "slot": "2030-02-30T10:00"}) == (
                400, {"error": "invalid_slot", "field": "slot"})
            print("PASS API-05 impossible date")
            assert call("POST", data={**valid, "patient_id": "SYN-1002"}) == (
                409, {"error": "slot_unavailable"})
            print("PASS API-06 duplicate slot")
            assert call("GET") == (200, {"appointments": [booking]})
            print("PASS API-07 state unchanged after rejected requests")
            assert call("DELETE", "/" + ident) == (200, {"id": ident, "status": "cancelled"})
            print("PASS API-08 cancel")
            assert call("GET", "/" + ident) == (404, {"error": "not_found"})
            print("PASS API-09 fetch after cancel")
        finally:
            server.shutdown()
            thread.join()

if __name__ == "__main__":
    check()
