# Evaluation protocol

## What has actually been measured
21 unit test methods passed, including 100 generated budget cases in one method.
The separate browser check verifies the sample disclosure, confirmation guard,
budget handling, beef filtering, no-solution response, allergy questions and mobile
width. Two HTTP response guards are also checked. These counts are not independent
restaurant observations and do not measure OCR accuracy.

## Real menu evaluation to conduct
Collect 10-15 menu photographs with permission or a documented permitted source.
Include printed menus, small text, glare, local abbreviations and at least one
unclear set-meal price. Crop out people and personal information. Record the source.
Two team members independently transcribe visible dishes and prices, reconcile
disagreements, and mark genuinely ambiguous entries unscorable for exact accuracy.
Run the same live model version and prompt for every menu. Store raw outputs and
latency in a private folder, with model name and date. Do not include secrets.

Measure dish recall = correctly matched visible dishes / scorable visible dishes.
Measure price accuracy = exact correct prices / scorable price entries, including
missed entries as errors. Report precision separately for generated menu entries.
Report uncertainty recall on genuinely ambiguous entries and fabricated-entry
count. Specify matching rules and denominators before running the comparison.
Compare a direct free-text prompt with the structured extract-confirm-calculate
workflow. Run at least three repeats if practical. Keep prompt/model/budget fixed.
Manually inspect unsupported ingredient assertions even when JSON validates.

## User study to conduct
Invite 5-8 consenting non-Cantonese-speaking volunteers. Use anonymous IDs only.
Tasks: select a meal under HK$60 without named beef, interpret a local expression,
and locate the staff allergy question. Counterbalance app and original-menu order.
Record completion and time. Ask ease/trust from 1 to 5 and one open question.
Report participants and limitations honestly. Do not fabricate a completed study.

## Updating the report
The included report and poster explicitly say real-image and user testing are
pending. Replace those statements only after actual observations are recorded.
Keep software test results separate from model and user evaluation.
