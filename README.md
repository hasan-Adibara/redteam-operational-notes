# Red team operations: the engagement is a system, and most of its failure modes are administrative

2026-11-04, 21:40 UTC. An operator RDPs into SQL01 with helpdesk credentials, clipboard disabled, and writes three lines into a journal before touching anything else. That journal entry matters more to the engagement's outcome than any exploit used that night. Enough reviewed operations that went sideways say this plainly: the exploit is never the expensive part. The failure is almost always operational -- an operator reused infrastructure the client had already seen, a persistence artifact outlived its removal plan, a report landed three weeks late and got read once. The industry sells offensive capability, but what separates a professional operation from a skilled intrusion is the discipline wrapped around the technique -- threat modeling the defense first, spending a finite detection budget deliberately, building infrastructure that fails gracefully, keeping records that turn the operation into remediation. These notes are that discipline, written the way I brief it to my own operators.

## The engagement plan is a threat model of the defense, and most teams skip it

Every engagement has two threat models: the client's attack surface and the client's ability to notice you. Teams are rigorous about the first and hand-wave the second. Before kickoff I want written answers to specific questions: which endpoint agent at what policy (is script block logging on -- the 4104 channel), is command-line auditing enabled (4688 with `CommandLine` populated needs two policies), does the SOC staff nights and weekends, what is the escalation path when we trip something, and what does the ROE say happens to the clock when they do. Answering these changes technique selection more than any lab result: an estate running full Sysmon with a 24x7 SOC is a different operation from one on default auditing, and running the same playbook against both either burns you in week one or under-tests the mature client.

The payoff is contractual, too. Write the threat model of the defense down and the debrief becomes evidence-based -- "we avoided technique X because your logging should see Y; here is whether it actually did" is a conversation that changes budgets, versus "we got Domain Admin," which changes nothing but ego.

## The noise budget: OPSEC as an account with a balance

Junior operators treat OPSEC as "be quiet." Senior ones treat it as a ledger, and I have started calling the whole discipline the noise ledger, because the mental shift from virtue to accounting is what actually changes behavior. The ledger: every action has a detection price and a purchase value, and the engagement has a finite balance -- not formally, but effectively, because a SOC that pages three times in week one watches differently in week two. The prices are estimable in advance if you have done the defensive threat model: a Kerberoast of the full SPN list costs hundreds of 4769s with a requester-service mismatch shape; a targeted roast of five accounts costs five events inside the noise floor; an RDP logon to an untouched server costs one 4624 type 10 a decent correlation rule owns. Every action gets three journal columns: what we did, what it could have tripped, and whether the objective justified the spend. Burning detections on a print server is spending a zero-day on a filing cabinet. What makes this real is objective-driven planning: each action is scored against the objective's path, and wandering is not authorized.

The journal has a second life nobody plans for: it is the report's narrative draft. Teams that keep the ledger write engagement reports in a day, because the evidence, the timeline, and the control analysis are already captured at the moment of action rather than reconstructed from memory two weeks later. Teams that do not keep it produce reports where the most interesting behavior is undocumented because nobody remembered doing it. The format matters less than the habit -- mine is a per-engagement markdown file with one block per action:

```

# 2026-11-04 21:40 UTC -- op: lateral to SQL01 (T1021.001)

what:   RDP via stolen helpdesk creds from WKS14, disabled clipboard
price:  4624 type 10 from WKS14 -> SQL01 (anomalous pair, low freq)
        4771 noise from earlier spray attempt: 3 (budget spent)
why:    objective path -- SQL tier -> payment processing environment
next:   schedule removal review with peer at 48h checkpoint
```

Three fields in that entry do the real work: `price` (the detection cost, honestly estimated at the moment of action), `why` (the objective link, which is what separates movement from wandering), and `next` (where removal plans and cleanup obligations live so they cannot be forgotten).

## The operator's forks: forks where operations are won or burned

The forks in an operation are rarely technical; they are spending decisions. Fork one, week one: logging posture is unknown on one subnet and you want to move. The tempting option is to probe it directly -- one scan, one answer. Wrong turn: the probe is the first entry in their detection story about you, and you spent clean reconnaissance on a question a passive answer would have settled (watch broadcast traffic, read DHCP and DNS from an already-owned low-value host). Fork two, the credential fork: you hold two credential sets, one from phishing (loud provenance, likely already tripped something) and one from a quiet LLMNR capture. The tempting option is to use the phishing creds first because they are "better" -- more privileged. Fork three, the one that separates teams: mid-operation an out-of-scope system sits on the objective path. The tempting option is the improvised workaround "just this once." Wrong turn -- the scope document exists precisely for the 2 a.m. version of this decision: improvising converts a professional engagement into an unauthorized intrusion with paperwork. The fix is pre-decision: forks like this get written answers in the ROE before kickoff, because decisions made calm survive fatigue and decisions made tired do not. I watched an operator mid-chain face exactly this; the pre-decision in the ROE ended the conversation in ten seconds.

## Infrastructure fails administratively, so it is decided before day one

C2 infrastructure failures are pre-engagement failures wearing an operational costume. A phishing callback landing on an IP with a bad reputation, a teamserver whose TLS certificate is the framework default self-signed key, a redirector that resolves both the C2 stage and the operator's SSH port from the same address -- each is a self-inflicted detection, and none of them are technical problems. The design questions are: how many layers sit between implant and teamserver, what does the traffic look like to a passive sensor, and what happens when the client's DNS filter blocks the first-stage domain mid-operation. The mechanics I standardize on are deliberately boring -- a redirector that forwards and logs nothing:

```
# redirector: plain TCP forward, no shell, no logs of implant traffic
socat TCP4-LISTEN:443,fork,reuseaddr TCP4:10.66.0.10:443
# operator path: only via SSH, only via key, never the implant port
ssh -i ~/.redteam/rt_key -J jump@r2.ops.example rt@r1.ops.example
```

The rule underneath the mechanics: no artifact inside the client environment should contain the address of anything you cannot afford to lose. A staged loader embedding the teamserver URL hands responders the whole chain; one that knows only a single redirector burns one VPS. Price infrastructure like the operation prices noise: a bare VPS costs a few dollars a month and a bad-reputation report costs the first callback -- domain reputation accrues from registration day, which is why operational domains are registered weeks ahead and warmed, not bought the night before launch. The same discipline applies to the operator's workstation: the client-facing laptop that touches the target network should not hold the report, the scope document, and the client's credentials -- the day the engagement ends is not the day the data stops being sensitive.

## Week three is where discipline decays

Every long engagement has the same shape: high discipline in week one, decay by week three. Fatigue produces lazy artifacts -- working-hours patterns that let the SOC fingerprint the operator's timezone, payloads reused across targets so one sample burns all of them, tool drops with world-readable ACLs, lockouts on exactly the accounts the ROE said to protect. The countermeasures are procedural, not motivational: rotate operators on long-duration access, run a peer review every 48 hours ("walk me through everything you touched in the last two days as the blue team would see it"), and one standing rule enforced without exception -- every persistence artifact gets a removal plan written at the moment of creation, into the journal, with the artifact's exact identifier (the scheduled task name, the `Run` key value name, the service ImagePath). Unlogged persistence is the classic red team sin. It surfaces months later as an unexplained compromise and torques the trust the practice depends on. One review tells the story: an operator left a WMI event subscription in place past the window, the client's next vendor found it, and the argument about who left it cost more than the engagement. The journal entry that would have prevented it cost thirty seconds.

## Reporting is the product; the operation is its supply chain

A red team engagement that ends with an email of findings has failed at its actual purpose, which is changing the client's risk. The report I want reads three answers from the client's chair: what could happen to us, what stopped it and what did not, and what we fix first. Attack-path narratives -- foothold to business impact, every hop annotated with the control that should have intervened -- carry more remediation value than any individual finding, because organizations fix paths, not CVEs. The annotation is where the journal pays out again: "hop 3, credential reuse from jump host to SQL tier, blocked by nothing; control that should have intervened: tiered admin model." That sentence is a backlog ticket with an owner. The debrief with the blue team is part of the work, not a courtesy: every detection that fired, every one that should have and did not, mapped to their actual telemetry. Skipping that debrief converts the operation into an expensive intrusion with paperwork.

## The detection ledger: what an operation owes the defender

An operation that generates no telemetry has told the client nothing except that they are blind, which they did not pay to learn. What I actually hand the defender at close-out:

| Operation phase | Artifact / behavior | Defender-side identifier | Honest noise level |
|---|---|---|---|
| Recon | scan bursts, DNS enumeration | firewall/IDS flow records, DNS query logs | medium |
| Initial access | phishing payload execution | Office child-process Event 4688, AMSI 4104 hits | low |
| Foothold | loader + stage on disk | file-create telemetry, Sysmon Event ID 11/15 | low |
| Lateral movement | remote service/task creation | Event 4698, 7045, 4624 type 3 from odd sources | low |
| Credential access | LSASS handle requests | Sysmon Event ID 10 access `0x1010` on lsass.exe | very low |
| Collection/staging | archive + exfil bursts | DLP, egress volume anomalies | medium |

That table is a debrief agenda, not decoration: each row is a conversation about whether the sensor saw it, whether anyone was watching, and what it would take to alert on it. The asymmetry that defines the whole discipline: the attacker needs one quiet path, the defender needs every sensor fed -- so the operation's obligation is to tell the defender exactly which paths existed.

## Failure modes: how operations actually die

The failure taxonomy I have collected across reviews is administrative, and each entry has a signature, a notice point, and a wrong recovery. Infrastructure reputation death: callbacks stop mid-operation; the signature is a beacon that checks in then never completes. The wrong recovery is registering a fresh domain the same night (reputation debt, now, from zero); the right one is failing over to the pre-warmed second domain registered weeks ago. Loss of the journal: a laptop dies with the only copy of the removal plans. The wrong recovery is reconstructing from memory during cleanup, which is how artifacts get missed; the right one is nightly sync to team storage, a control so cheap its absence is inexcusable. Credential lockouts from spray testing: the signature is helpdesk tickets, the notice point immediate. The wrong recovery is continuing "more carefully" on the same accounts; the right one is stopping, switching to the ROE's sacrificial list, and logging the spend. Every one of these failures was survivable with a procedure written before the operation; every one of them became a crisis precisely where the procedure was missing, and that pattern -- not any exploit gap -- is what the discipline in these notes exists to close.

## Where the ethics live

Rules of Engagement are operational controls, not paperwork. The scope document names the systems we may touch and the ones that trigger an executive lockout if we do; stop conditions are decided while calm -- a production-critical and fragile domain controller, or signs of a pre-existing real intrusion (both happen; the correct response to the second is to stop and escalate through the engagement manager). Teams that make these calls in advance never make them tired at 2 a.m., and pre-decision is what lets the client trust the next engagement.

Operations are judged years later, by whether the client got safer -- not by whether you got in, because getting in is usually the easy part.

The best red team operators are not the ones with the best exploits -- they are the ones who spend their detection budget like it is real money, because to the client, it is.

Before each engagement ask the only question that matters: what will the blue team see in the first hour, and is that the story you intended to tell? Budget checks keep that story honest -- if infra costs 2 + 3 = 5 hours to stand up and tear-down takes about 2 more, the engagement price includes roughly 7 hours nobody sees in the report.

## The counterargument: the strongest defense is a SOC with hunting autonomy -- and its enemy is its own alert queue

A SOC whose analysts have protected hours to hunt -- not triage, hunt -- finds the noise-ledger discrepancies this file keeps describing: the anomalous logon pair that rule-based correlation scored low, the pattern that only makes sense across three data sources nobody joined. The alert queue is the enemy because it is infinite, measurable, and backed by an SLA; hunting is finite, hard to measure, and backed by conviction. Autonomy erodes whenever the queue spikes -- exactly when the patient adversary is moving. The counter-move is structural: cap the queue by tuning (with the noise ledger as evidence) and defend hunting hours in the budget as a control with a measured yield -- cases opened per hunting hour, findings no alert would have produced. The adversary's side of the dialectic: they assume you hunt only after alerts, so their low-and-slow activity generates none. What does an operation look like that assumes the opposite -- that you hunt first? It assumes its infrastructure is burned within days and plans accordingly; your hunting cadence becomes one of the few things that changes their behavior. 

## A full walk-through: one lateral movement from decision to journal entry

Follow the operator's fork and the defender's parallel view. (1) Decision -- two paths to the objective: a loud tool that maps shares in bulk, or a quiet pass keyed off already-collected LDAP reads. The noise ledger says the tool costs three likely detections; the ledger's balance is thin after the phishing stage, so the quiet path wins. (2) Execution -- the operator authenticates with one harvested credential to one file server, reads one share listing, and stops, journaling each action with the detection it expected to produce. (3) Defender's view -- the logon pair (source workstation, target, new account-server combination) lands in the SIEM; a correlation rule exists but its threshold is two events, and there is one. (4) The gap -- a hunting analyst running the baseline query from the ledger would see the pair inside a day; the alert queue does not surface it for weeks. (5) Divergence -- the operator's journal shows what they expected the blue team to see; the retrospective shows what they actually saw; the delta is the engagement's most valuable deliverable. (6) Close -- the journal entry, the telemetry export, and the missed-detection note become one report finding with a fix: lower the threshold with the measured noise attached, or schedule the hunt. The trace is six steps and only one is the attacker; the rest is the accounting that makes the improvement real.

## Actor tiers on the same weakness

A commodity ransomware affiliate laterally moves with loud tooling and harvested volume; alert-driven detection catches them, and their dwell time is measured in the hours your queue takes to surface a threshold. A patient operator moves with single-touch credentials and native tools, generating exactly the pairs this file says correlate manually; only hunting autonomy meets them, and only if the hunting cadence beats their patience. A state-tier adversary treats your SOC's known alert catalog as terrain -- they move inside thresholds deliberately, and their real worry is an analyst who hunts without a lead. 

## Detection artifact: anomalous interactive logon pair

```text
# detection_rule: anomalous interactive logon pair (hunt-first variant)
# intent: detect single-instance lateral logons that thresholds dismiss
DATA:      4624 type 3/10 (or equivalent SSO auth logs), 90-day history
MODEL:     per account: historical set of (source_workstation, target_server)
           per workstation: historical set of accounts authenticating from it
MATCH:     logon pair absent from BOTH historical sets (bidirectional novelty)
SCORE:     novelty weight + account privilege + source host asset class
ALERT-A:   privileged account, novel pair, off-hours -> P2, hunt lead, not page
ALERT-B:   workstation authing as two accounts to same target in 1h -> P3
SUPPRESS:  documented admin jump patterns; SCCM-style service accounts
TUNE:      noise ledger review monthly; every suppression gets a reason string
HUNT:      weekly query exports all novel pairs regardless of score
```

The design point is that ALERT-A routes to a hunt queue, not a page -- the signal's value is as a lead for an analyst with time to pull the thread.

## What I would hunt next

Two threads. First: journal-to-telemetry reconciliation as a repeatable service -- if operators journal expected detections and the blue team exports actual ones, the delta is computable per engagement, and a year of deltas would show which detection classes systematically fail; I have never seen the comparison automated. Both need engagement data that already exists but is not kept in a computable form, which is the theme of this whole file.

## Proof of concept

v5-poc/redteam-operational-notes-poc.py is the noise ledger reduced to stdlib: it reads the engagement journal fixture, prices each line by op-class (quiet 1, warm 3, loud 10 units), and balances every day against the signed budget. The core:

```python
counts = {k: days[day].count(k) for k in COST}
spent = sum(COST[k] * c for k, c in counts.items())
verdict = "OK" if spent <= BUDGET_PER_DAY else "OVER"
if spent >= HOLD_THRESHOLD:
    note = " -- hold loud ops"
```

Expected output: one `[day N]` line per journal day with the quiet/warm/loud counts and `budget=OK` or `OVER`, then a `[ledger]` summary naming the day with the largest overrun and a `[action]` line telling the operator which day now requires written client acknowledgment before the next loud op. The fixture breaches on day 2 -- 26 units against a budget of 12 -- which is exactly how a real week-two operation dies: not with one loud act, but with a string of defensible ones that never got re-planned.

## The lab

v5-lab/redteam-operational-notes-lab.yml runs the adjudicator in a stock python container against the journal fixture in v5-lab/redteam-operational-notes-fixture/. No network, no implants: the point of the exercise is that an operation's administrative controls are testable artifacts, and a ledger that only lives in the operator's head is a control that cannot fail safely because it cannot be read.

---

**Hasan Adibara** -- Pentest Team Lead (MTN Irancell), Red Team Operations, Web & Network Penetration Testing. PTES / OWASP / MITRE ATT&CK.

## The senior view

### What stops working at scale
The noise ledger and infrastructure discipline carry a two-week engagement; multi-month operations die on *administrative decay* — operator drift, evidence sprawl, and the quiet renegotiation of scope that happens over chat. The senior surface is running the operation as a system: decisions logged with rationale at the time they are made, scope changes ratified in writing, and the operational timeline maintained as evidence-grade record because it will be read by lawyers, not just engineers.

### What senior operators do differently
Three capabilities past hygiene: infrastructure redundancy that anticipates attribution (each egress disposable, each persona isolated, the operation never depending on a single redirector), the *detection ledger* kept current in real time — every confirmed or suspected defender action recorded and used to re-price remaining objectives — and the close-out discipline: restoration of state, credential hygiene, and a debrief that captures what the operation taught you about this client rather than what it taught you about tooling.

### The hand-off
The defender-interaction loop is `purple-team-exercises`; infrastructure specifics pair with `c2-infrastructure-notes`; the reporting product craft is `security-reporting-executive-brief`.
