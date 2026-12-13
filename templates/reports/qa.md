# QA report

Issue/PR, verified target, Scope v1 digest, exact head, environment, independent
QA worker and session.

Map each approved criterion ID to its command or scenario, expected and actual
result, status and evidence. Use `pass`, `fail` or `not_run`. A pass requires
an evidence reference. A skipped criterion needs a reason. Any mandatory
failure or skip blocks merge readiness. Link reproducible defects and record
retest and regression evidence after fixes.

Include applicable security criteria and negative cases using synthetic data.
Distinguish runtime checks from configuration inspection. Explain N/A and mark
unavailable mandatory checks not run. Link accepted exceptions and their owners.
