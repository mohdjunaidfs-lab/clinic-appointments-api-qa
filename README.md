# Clinic Appointments API | Postman QA Portfolio

This practice project tests a fictional appointments API. The key question: **Can a valid appointment be booked and found again without allowing an invalid or conflicting booking to change the schedule?**

It uses a local Python mock. It is not OpenEMR, a live clinic, or an integration with any external service. The server listens only on the computer running it, stores state in memory, and uses fictional data. Authentication, performance, and production security are outside this exercise.

## Run locally

Run `python3 mock_api.py` from the project folder and leave it running. The API needs Python 3.9 or later and no extra Python packages. The default URL is `http://127.0.0.1:8765`.

**Run all nine requests together:** with Node.js installed, run:

```sh
npx --yes newman@6.2.1 run Clinic-Appointments.postman_collection.json
```

**Run in Postman Desktop:** import `Clinic-Appointments.postman_collection.json`, then open and send API-01 through API-09 in order. If Postman Local View converts the collection to YAML, check the collection's Variables tab for `appointmentId`. If it's missing, add it with the initial value `UNSET`. API-02 replaces that value with the ID returned by the mock. On the tested Mac setup, the individual requests passed; the one-click Desktop Runner returned “Empty request URL.” Use Newman for the verified one-command run.

Start with an empty mock server. An interrupted run can leave a booking that conflicts on the next run. To reset this in-memory mock, stop it with Control+C and restart it. If port 8765 is occupied, start with `python3 mock_api.py --port 8766` and change `baseUrl` to `http://127.0.0.1:8766`.

## Test coverage

| Case | What it checks | Expected |
|---|---|---|
| API-01 | List appointments | 200 and an array |
| API-02 | Book a valid appointment | 201, identifier and matching details |
| API-03 | Retrieve the same appointment | 200, same identifier and details |
| API-04 | Omit patient ID | 400, error identifies the missing field |
| API-05 | Submit an impossible calendar date | 400, invalid slot |
| API-06 | Book a slot already occupied | 409, slot unavailable |
| API-07 | List after rejected requests | Original appointment only, with unchanged details |
| API-08 | Cancel the appointment | 200, the same ID marked cancelled |
| API-09 | Retrieve after cancellation | 404, not found |

The status codes and error labels are the contract of this mock, not general claims about how every appointments API behaves. See [Postman’s Newman guide](https://learning.postman.com/docs/collections/using-newman-cli/installing-running-newman) for an optional command-line collection run.

## Independent verification

Run `python3 verify_api.py` to exercise the same workflow without Postman. It starts and stops a fresh local server automatically. See `http-verification.txt` for the recorded HTTP results. This independent check is not a recording of a Postman desktop run.

The exported collection passed **9 requests and 29 assertions** in Newman 6.2.1. The same nine requests and 29 assertions also passed when sent individually in Postman Desktop. See [execution evidence](execution-evidence.md).
