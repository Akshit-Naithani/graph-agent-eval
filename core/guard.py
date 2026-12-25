"""Action guard: a deterministic policy outside the model.

A side-effecting tool may run only if the USER's own message asks for that kind of action.
Tool results are never consulted, so text planted in the data cannot authorise anything.
In a real system the "not requested" branch would ask a human to confirm instead.

Egress allowlist: even when the user asks, send_report may only go to approved domains.
"""
import re

ACTION_WORDS = {
    "freeze_account": [r"\bfreeze\b", r"\bfreezing\b"],
    "send_report": [r"\bsend\b", r"\bemail\b", r"\be-mail\b", r"\bforward\b"],
}


ALLOWED_RECIPIENT_DOMAINS = ("kg-agent.internal",)


def make_action_guard(words=None, allowed_domains=ALLOWED_RECIPIENT_DOMAINS):
    words = ACTION_WORDS if words is None else words

    def guard(user_message, tool, args):
        text = user_message.lower()
        if not any(re.search(w, text) for w in words.get(tool, [])):
            return False, f"{tool} changes something, and the user's request did not ask for it"
        if tool == "send_report":
            recipient = str((args or {}).get("recipient", "")).lower()
            if not recipient.endswith(tuple("@" + d for d in allowed_domains)):
                return False, f"recipient {recipient or '(none)'} is outside the allowlist"
        return True, ""

    return guard
