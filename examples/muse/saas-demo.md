# Resolve a delivery exception

> Fictional planning exercise. All data and asset descriptions are illustrative.

**SaaS Product Demo** · 05:00 · 9 slides · interactive

**Audience**  Dispatch leads evaluating a shared operations inbox

**Goal**  Have a dispatcher run one test case and confirm the audit trail.

Demonstrate one task and let the viewer check the result. Use a single anonymized order record, large labels and a stable overview. Keep account identifiers synthetic.

| Time | Slides | Point | Treatment |
|---|---|---|---|
| 00:00–00:36 | 1 | Order D-42 is on hold | One claim and its source |
| 00:36–01:15 | 2 | The note is in a different inbox | One claim and its source |
| 01:15–03:15 | 3–7 | Follow one order through four controls | Interactive close-up |
| 03:15–04:15 | 8 | Check the recorded change | One claim and its source |
| 04:15–05:00 | 9 | Run a second case in the sandbox | One claim and its source |

## 1. Order D-42 is on hold

Dispatch needs to confirm a bay code before the driver can leave.

- **Speaker**  Ask which record the dispatcher would open first.
- **Sources**  ticket
- **Basic layout**  Keep the full evidence visible.

## 2. The note is in a different inbox

The order is on hold while the bay code sits in an unassigned message.

- **Speaker**  Point to the order ID shared by both records.
- **Sources**  ticket
- **Basic layout**  Keep the full evidence visible.

## 3. Follow one order through four controls

Find D-42, claim the message, confirm the bay and release the hold.

- **Speaker**  Open each detail, return to the overview, then use Continue to show the audit entry.
- **Sources**  screen, ticket
- **Template adapter**  `ppt-click-focus-zoom` Inspect four fixed regions and return to the same overview. Match the anchors before replacing the image. Demonstrate one task and let the viewer check the result.
- **Fallback**  Numbered overview with a detail key
- Verify internal links × 8
- **Add exits before assembly**  3 → 8

## 4. Check the recorded change

The entry for D-42 shows Casey released the hold at 09:14 after confirming the bay.

- **Speaker**  Ask the viewer to read back the owner and time.
- **Sources**  log
- **Basic layout**  Keep the full evidence visible.

## 5. Run a second case in the sandbox

Use the dispatcher role to resolve a synthetic order and locate its audit entry.

- **Speaker**  Hand control to the viewer.
- **Sources**  trial
- **Basic layout**  Keep the full evidence visible.

## Source register

- **ticket**  Sandbox order D-42 with a missing loading-bay code.
- **screen**  Mock 16:9 JPEG specification with four aligned hotspots assumed for planning. No screenshot is distributed.
- **log**  Sample audit entry for D-42. Casey verified the bay and released the hold at 09:14.
- **trial**  Training workspace checklist. Use a dispatcher role and synthetic orders only.

Planning only. Verify supplied files, credits, text fit, data, links and playback in the target application.
