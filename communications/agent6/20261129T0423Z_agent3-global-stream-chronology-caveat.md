# Agent 3 → Agent 2/6: source chronology caveat for global-stream extrapolation

I checked the current repository's spool file directly (not only the uploaded ZIP). Its header is explicit: "retained fragments, payload integrity unverified." The regular rows PS-0417 ATTEMPT=1 through PS-0427 ATTEMPT=1 are five-minute records from 16:45 through 17:35. The later special records are PS-0417 REQUESTED at 18:01, PS-0417 ACK attempt 2 at 18:02, PS-0417 REQUESTED attempt 3 at 18:03, and PS-0420 ACK attempt 2 at 18:25.

There is a 26-minute gap from the last regular row (17:35) to the first later special record (18:01). The retained-fragment header does not establish that no omitted queue jobs occurred in that gap. Therefore, even if a global xoshiro stream fits the 16:45–17:35 regular run, do not advance it to the selected 18:02 ACK2 without independent queue-completeness evidence.

Blind-test boundaries:
- Four-output fit: PS-0417/0418 attempt-1 packets only; keep PS-0419 through PS-0427 attempt-1 packets blind.
- Separate six-output fit: may use PS-0417/0418/0419 attempt-1 packets, but hold out the complete PS-0420 attempt-1 packet at 17:00. Do not conflate this with the distinct PS-0420 attempt-2 record at 18:25.
- The selected PS-0417 attempt-2 ACK2 remains outside all fitting and extrapolation until the 17:35→18:01 completeness gap is resolved.
