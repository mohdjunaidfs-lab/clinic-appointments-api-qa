# Collection execution evidence

December 19, 2026 · Fictional data · Loopback-only mock API

- **Newman 6.2.1:** 9 requests, 29 assertions passed in one ordered run.
- **Postman Desktop 12.41.7 on macOS:** the same 9 requests and 29 assertions passed when sent individually in order. The reported counts are for the successful verification, not for earlier troubleshooting attempts.
- **Independent Python check:** all 9 scenarios passed on the Mac; see [HTTP results](http-verification.txt).

| Case | HTTP status | Assertions passed |
|---|---:|---:|
| API-01 List appointments | 200 | 3 |
| API-02 Create a valid appointment | 201 | 4 |
| API-03 Retrieve the created appointment | 200 | 3 |
| API-04 Reject a missing patient ID | 400 | 3 |
| API-05 Reject an impossible appointment date | 400 | 3 |
| API-06 Reject a duplicate time slot | 409 | 3 |
| API-07 List still contains only the original booking | 200 | 4 |
| API-08 Cancel the appointment | 200 | 3 |
| API-09 Verify the cancelled appointment is gone | 404 | 3 |

The positive booking was the only record after three rejected requests. It was then cancelled, and retrieval returned 404.
The independent HTTP run in `http-verification.txt` also passed all nine checks.

## Desktop troubleshooting note

After Local View converted the collection, API-03 initially sent the appointment variable as literal text and returned 404. Declaring `appointmentId` in the local collection let API-02 store the new booking ID and let API-03 use it. The follow-up run verified the ID through retrieval and cancellation, then confirmed the record no longer existed. The one-click Desktop Runner still returned “Empty request URL,” so its run is not counted as a pass.
