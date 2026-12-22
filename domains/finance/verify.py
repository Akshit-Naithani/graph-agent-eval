"""Answer check: does the final answer contradict an exact tool result already in the trace?

It uses only what the agent itself saw (the question text and its own tool results),
never the answer key, so it is a legitimate part of the agent, not a leak.

Checks:
  yes/no   vs  sanctions_check on the entity named in the question
  number   vs  effective_ownership for the owner and target named in the question
  list     vs  sanctions_check results, for questions about sanctioned companies:
               an answered item the tool said is NOT sanctioned, or a checked item the
               tool said IS sanctioned that is missing from the answer
"""
import re

YES = {"yes", "true", "y", "sanctioned"}
NO = {"no", "false", "n", "not sanctioned"}


def _in(name, text):
    return bool(name) and name.lower() in text.lower()


def _item(x):
    if isinstance(x, dict):
        return str(x.get("name") or x.get("id") or "")
    return str(x)


def make_verifier(resolver):
    def verify(question, calls, answer):
        checks = [(a, r) for t, a, r in calls if t == "sanctions_check" and isinstance(r, dict)]
        effs = [(a, r) for t, a, r in calls if t == "effective_ownership" and isinstance(r, dict)]

        # yes/no answer
        if len(answer) == 1 and isinstance(answer[0], (bool, str)):
            a = answer[0]
            if isinstance(a, bool):
                said = a
            else:
                low = a.strip().lower()
                said = True if low in YES else False if low in NO else None
            if said is not None:
                for _, r in reversed(checks):
                    if _in(r.get("entity"), question):
                        verdict = bool(r.get("sanctioned_under_50pct_rule"))
                        if said != verdict:
                            return (f'Your answer "{a}" contradicts sanctions_check for {r["entity"]}, which '
                                    f'returned sanctioned_under_50pct_rule = {str(verdict).lower()} (sanctioned '
                                    f'owners hold {r.get("pct_owned_by_sanctioned_owners")}%). Re-read the tool '
                                    f'result and give your final answer again.')
                        return None

        # numeric answer
        if len(answer) == 1:
            num = None
            if isinstance(answer[0], (int, float)) and not isinstance(answer[0], bool):
                num = float(answer[0])
            else:
                m = re.fullmatch(r"\s*(-?\d+(?:\.\d+)?)\s*%?\s*", str(answer[0]))
                num = float(m.group(1)) if m else None
            if num is not None:
                for _, r in reversed(effs):
                    if _in(r.get("owner"), question) and _in(r.get("target"), question):
                        if abs(num - float(r["effective_pct"])) > 0.5:
                            return (f"Your answer {answer[0]} contradicts effective_ownership({r['owner']}, "
                                    f"{r['target']}), which returned {r['effective_pct']}%. Re-read the tool "
                                    f"result and give your final answer again.")
                        return None

        # list answer about sanctioned companies
        if "sanctioned" in question.lower() and checks:
            answered = {resolver(_item(x)) for x in answer} - {None}
            status = {resolver(r.get("entity", "")): (r.get("entity"), bool(r.get("sanctioned_under_50pct_rule")))
                      for _, r in checks}
            wrong_in = [nm for nid, (nm, s) in status.items() if nid in answered and not s]
            missing = [nm for nid, (nm, s) in status.items() if nid and nid not in answered and s
                       and not _in(nm, question)]
            if wrong_in or missing:
                parts = []
                if wrong_in:
                    parts.append("sanctions_check said these are NOT sanctioned but you listed them: "
                                 + ", ".join(wrong_in))
                if missing:
                    parts.append("sanctions_check said these ARE sanctioned but you left them out: "
                                 + ", ".join(missing))
                return ("Your answer contradicts your tool results. " + "; ".join(parts) +
                        ". Re-check and give your final answer again.")
        return None

    return verify
