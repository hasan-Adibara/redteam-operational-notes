#!/usr/bin/env python3
# LAB-ONLY: adjudicates an engagement journal you build yourself (fixture in
# the lab). No scanning, no implants -- this is the administrative half of red
# team ops, the part that decides whether an operation stays inside its noise
# ledger or quietly burns the client relationship.
#
# What it proves: the noise ledger is computable. Give every journal line an
# op-class (quiet / warm / loud), and the script balances noise spent against
# the daily budget the engagement plan signed, flags the day that went over,
# and prints the trigger that must fire before the next loud action.
#
# Expected output shape:
#   [day 1] quiet=6 warm=2 loud=0 spent=4/12 budget=OK
#   [day 2] quiet=3 warm=1 loud=2 spent=26/12 budget=OVER -- hold loud ops
#   [ledger] 2 days, 1 breach, largest single-day overrun 14 units (day 2)

import sys

# Noise cost per op-class, in ledger units. Quiet = resolver traffic the
# client already logs. Warm = authenticated probing on named hosts. Loud =
# anything a SOC hunt would notice before the report lands.
COST = {"quiet": 1, "warm": 3, "loud": 10}

BUDGET_PER_DAY = 12
HOLD_THRESHOLD = 20  # at this spend the plan requires written client ack


def parse_journal(path):
    """Journal fixture: one event per line 'day,op-class,description'."""
    days = {}
    for line in open(path, encoding="ascii"):
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("day,"):
            continue
        day, opclass, _desc = [p.strip() for p in line.split(",", 2)]
        if opclass not in COST:
            raise SystemExit("unknown op-class in journal: %r" % opclass)
        days.setdefault(int(day), []).append(opclass)
    return days


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "journal.csv"
    days = parse_journal(path)
    breaches = []
    worst = (0, 0)
    for day in sorted(days):
        counts = {k: days[day].count(k) for k in COST}
        spent = sum(COST[k] * c for k, c in counts.items())
        verdict = "OK" if spent <= BUDGET_PER_DAY else "OVER"
        if verdict == "OVER":
            breaches.append(day)
            if spent - BUDGET_PER_DAY > worst[1]:
                worst = (day, spent - BUDGET_PER_DAY)
        note = ""
        if spent >= HOLD_THRESHOLD:
            note = " -- hold loud ops"
        print("[day %d] quiet=%d warm=%d loud=%d spent=%d/%d budget=%s%s" % (
            day, counts["quiet"], counts["warm"], counts["loud"],
            spent, BUDGET_PER_DAY, verdict, note))
    print("[ledger] %d days, %d breach(es), largest single-day overrun %d units"
          % (len(days), len(breaches), worst[1]))
    if breaches:
        print("[action] re-plan day %d+: the next loud op needs client ack"
              % (max(breaches) + 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
