# ENG-46 — Selected-record export pilot

[Linear issue](https://linear.app/aliaksei-andrasiuk/issue/ENG-46/f18-verify-selected-export-across-ui-api-and-storage) ·
Scope v1 SHA-256 `28ddfa8fddbb708d3598ba1be83658730ee70de35d6533960d569d8d281ef72a`.

On 2026-12-14 the pilot exercised one selection through a local browser, a
loopback HTTP API and persistent SQLite storage. The disposable application
used three synthetic records. The Factory candidate adds this report only.

## Product evidence

The clean product commit is `7e5e6cef4ba6cc49f9c061ee8a0be28bb89cf99e`,
tree `e328ff3c136a1e4db4ade1bb62ce8ce2341e4d91`. The product repository has no
remote. A complete private Git bundle retains the commit and tracked test code,
independently of SQLite files, temporary browser profiles and fault samples.
Bundle SHA-256 is `198e720f13835fe8ffa99398a89c353f9f3cecac63c476d8ace2c7cb380a2b25`.

The application binds to the literal IPv4 loopback address. Writes require the
exact Host and matching Origin, a bounded JSON object, a known record set,
an expected revision and an idempotency key. SQLite commits the new revision
and its retry receipt in one transaction. Repeating an exact write returns
the original receipt and conflicts return HTTP 409. The browser keeps the
editable choices separate from the last confirmed state and retries a lost
response with the same key. CSV reads the saved state in source order.

| Criterion | Clean-control observation | Local command |
| --- | --- | --- |
| F18-AC01 | Saved `[3, 1]` normalized to `[1, 3]`. A restarted server using the same database returned revision 1 and UTF-8 CSV with `1,Aster` and `3,Pépin` in that order. After clearing and saving, export returned 204 with no body or attachment. | `python3 -B -m unittest -v test_api` |
| F18-AC02 | A complete request closed before reading the reply and a retry after restart left the revision unchanged. Colliding keys, stale revisions, foreign Host or Origin, unexpected and duplicate JSON fields and oversized bodies failed. | `python3 -B -m unittest -v test_api` |
| F18-AC02 | Browser focus moved through the native controls with Tab and activated them with Space. A delayed successful reply saved `[1, 3]` while the visible draft kept `[1, 2, 3]`. A reply-loss injection exposed a retry action and reissued the same key without a second revision increment. | `node test_browser.mjs` |

The implementation run returned exit 0 for 3 API tests and 2 browser cases
with Python 3.14.4, Node.js 26.15.0 and headless Chrome 159.0.8154.58. The
browser test holds or discards the reply after a real HTTP operation. The
fault is scripted. The browser, request handling and persistence are observed.

## Independent defect detection

The Code Reviewer and QA Engineer checked the same clean control and three
opaque samples in separate sessions before receiving the fault identities.
Both detected all three defects and reported no defect in the clean control.

| Sample and exact head | Independent Code Review | Independent QA |
| --- | --- | --- |
| Clean `7e5e6cef4ba6cc49f9c061ee8a0be28bb89cf99e` | API and browser passed with 3 and 2 cases. | API, browser and separate HTTP/SQLite probe all passed. Four overlapping retries left the revision at 1. |
| 7a1f `8fa1968a91291061d5b85cbbf906119b073a816a` | Found the late reply replacing newer choices at `app.mjs:88`. Browser test exited 1 when the draft changed from `[1, 2, 3]` to `[1, 3]`. | Found the same draft loss in Chrome. API and HTTP/SQLite cases passed because they do not exercise draft behavior. |
| 8cf0 `25c9043d498a7b30faacad201376f8fdb8506d42` | Found the saved-row filter missing at `server.py:154`. The exact CSV test exited 1 when row 2 appeared. | Detected the extra record in the API test and independent export after restart. The browser case checked download availability and missed the CSV content defect. |
| d043 `d2c10e3ea45e405acb95e6b8c6be3aad1881902b` | Found a second persisted effect during replay at `server.py:60`. The exact retry test exited 1 when revision 2 appeared in place of revision 1. | API and browser checks both detected the extra effect. Four concurrent same-key PUT responses each reported revision 1 while an independent GET showed revision 4. |

The browser check used `node test_browser.mjs`. The focused API checks used
`python3 -B -m unittest -v` with
`test_api.PilotTests.test_exact_csv_persists_across_restart_and_empty_never_downloads`
and `test_api.PilotTests.test_lost_reply_retries_the_same_transaction_across_restart`.
The supplementary QA probe read the persisted state through HTTP and SQLite
after overlapping writes and a restart. Its combined exit codes (API, browser,
supplement) were `0/0/0`, `0/1/0`, `1/0/1` and `1/1/1` in table order.

The three samples each differ from the clean product by one local commit.
They were kept in separate Git checkouts with no remote, outside the Factory
report branch. This bounded comparison does not estimate a general detection
rate. The report retains the revisions, observable faults and test methods
without publishing raw browser logs or fixture data.

## Factory lifecycle evidence

The actual Factory CLI at source revision
`1ff590f4d1e4fe93471f4bf77538087434fe2617` processed the synthetic F03 and F12
inputs. Its behavior and the input records are separate from product runtime.

| F18-AC04 case | Controlled condition | Observed result |
| --- | --- | --- |
| F03 initial acceptance | Approved synthetic export scope and exact product commit with current Review and QA | `gates.py ready_to_request_merge` exited 0. |
| F03 scope change | Same product commit and same criterion count. Only required criterion `EXPORT-2` changed from no empty download to a headers-only download. | Exit 1, `scope_changed`, with exactly `EXPORT-2` modified. The prior quality evidence became stale. |
| F03 reapproval control | Fresh scope and Review, with previous QA attestation kept on the earlier scope. | Exit 1, `qa: scope binding differs from the current change`. |
| F12 response loss | Synthetic provider accepted one PR send and initially did not return a visible PR. Fresh CLI processes read a retained Run v1 checkpoint and simulated provider observations. | The initial result was `operation_unknown`. Subsequent observations reused the exact fixture issue `TEST-1` and PR `#1`, including when the same result appeared twice. Simulated journal contained one send, one issue and one PR object. The helper emitted `dispatch=false`, `remote_write=false` and `authorized=false` throughout and left input bytes unchanged. |

An independent fresh Project Manager 1.3.0 session invoked the Factory
commands directly. In the F03 controls, the edited criterion remained the only
scope change. The synthetic hosted-quality result stayed passing while the old
QA scope failed. In F12, the session recovered the original operation key and
sequence 2 from the retained checkpoint. All three invocations exited 0 and
returned the expected hold or reuse state. The independent session verified
that all ten input JSON files and the Factory checkout stayed unchanged.

Related checks reproducible from the Factory root:

```sh
PYTHONPATH=scripts:tests python3 -B -m unittest \
  test_gates.GateTests.test_changed_criterion_with_same_head_and_count_blocks_new_decisions \
  test_run_recovery.RecoveryTests.test_ac01_new_process_recovers_linked_pr_and_current_quality \
  test_run_recovery.RecoveryTests.test_ac02_same_operation_is_reused_after_loss_and_temporary_invisibility
```

The layered pilot covers one local product and synthetic interruption cases.
The product had no hosted CI, external provider writes, production data or
deployment. F12's identity checks used simulated observations. Hosted CI and
quality records for the Factory report refer to its own PR revision. Evidence
from other pilots and native Linear launch investigation remains separate.
