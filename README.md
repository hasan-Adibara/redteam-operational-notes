# Red Team Operational Notes

The parts of a red team engagement that determine whether it is useful happen between the tools: planning, OPSEC discipline, execution checkpoints, and the report. This repository collects operator notes from engagements where those parts were done well and from some where they were not, because both taught the same lessons with different tuition.

## Pre-engagement

Objectives are measurable end states, not activity lists. "Demonstrate access to the customer dataset and stage an exfiltration-sized archive" is an objective; "test the perimeter" is a mood. Objectives shape infrastructure, technique selection, and the stop conditions, and they are what let you answer at the debrief whether the engagement succeeded. Rules of engagement go in writing: allowed techniques, prohibited actions, stop conditions, emergency contacts, production windows, and the handling of any real credential or data encountered along the way. The blue team notification policy is agreed upfront and then honored, including the awkward checkpoint where the client asks whether the team saw something and the honest answer is "I cannot tell you until the window ends."

## OPSEC discipline

Infrastructure separation is the foundation: staging, operational, and target-facing assets never share hosting, domains, or certificates, and nothing is ever reused across clients. Domain and infrastructure acquisition gets hygiene checks before use: age of the domain, passive DNS history, reputation lookups, and category status, because a fresh domain with no history is its own detection. Payload discipline means unique payloads per engagement, metadata scrubbed, no cross-engagement indicators, and no tooling defaults left in place where the default is a fingerprint. The operator's rule that governs all of it: every action should be attributable to the adversary you are emulating. If an action is not in their playbook, you justify it in the plan or you do not do it, because unattributable creativity contaminates the detection lessons the client paid for.

## Execution notes

Checkpoint discipline is the practice of pausing at agreed points to validate that the engagement is on track toward objectives, and it is where engagements get rescued: half my adjustments to technique or pacing happen at checkpoints, not mid-stream. Detection awareness is the harder skill: when you are blocked, you must distinguish "defended" from "wrong technique" before concluding either, and the way to distinguish them is to vary the technique while holding the objective constant. I keep a per-action log with time, action, expected telemetry, and observed telemetry; that log is what turns "we think they did not see us" into a defensible statement. The evidence pipeline runs as you go: timestamped, hashed, structured. Reconstructing evidence after the fact is how reports become inaccurate, and an inaccurate report is worse than a thin one.

## Reporting

The report is the product. Everything else is scaffolding for it. My structure: observation, evidence, ATT&CK mapping, business impact, detection gaps, remediation. The ATT&CK mapping is precise (technique and sub-technique, not "malicious PowerShell") because precision is what lets the SOC turn the report into rules. The debrief separates "they were lucky" from "they were defended": a control that stopped you once by accident is a finding about luck, and a control that stopped you repeatedly by design is a defensive win worth naming in the report. Clients remember the defensive wins as vividly as the gaps, and engagements that only report gaps teach the organization that red teams are adversaries rather than instruments.

## Notes on the human layer

The operator notes also cover the unglamorous skills: briefing the client's engineers without condescension, handling the moment when a phishing click implicates a real employee (the report anonymizes, always), and managing the engagement's morale arc, because week-two doldrums are real and checkpoint reviews exist partly to keep operators honest with themselves about progress.

## Scope and authorization

These notes assume engagements executed under written authorization, scope, and rules of engagement, with client-specified notification and evidence-handling requirements taking precedence over anything here. Nothing in this repository is a substitute for the legal and contractual layer of an engagement; it is the operating layer on top of it.