# UC05 interactions

## Who sends which copy of the referral

The referral is pushed as a copy, and only the referrer changes it.

| Sender | What it sends |
|---|---|
| Referrer | The `ServiceRequest` (`active`) with the coordination `Task` |
| Receiving practice | Updates to the `Task` and its results. The Interaction 4 Bundle carries the referral **unchanged** (`active`) only so that the Bundle is self-contained |
| Referrer | Its own referral as `completed` (`interaction-04/servicerequest-sleep-to-dental-referral-completed.json`; in no Bundle, because this use case has no later interaction) |
