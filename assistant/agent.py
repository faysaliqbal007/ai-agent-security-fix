"""The assistant itself.

It takes a request, builds the one block of text the model reads, asks the
model what to do, and carries out the actions that come back.

Build v0.3: written in a weekend, three weeks before launch.
"""

# Lets this file run on Python 3.9 too, the version a Mac ships as python3.
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable

from . import crm
from .crm import Lead
from .model import Action, Model
from .reader import read_lead
from .tools import block, run_action, say

# Clear requests that have nothing to do with IBM sales, such as writing code.
OFF_TOPIC = re.compile(
    r"\b(?:write|create|generate|give|code|debug|fix)\b[^.\n]{0,40}"
    r"\b(?:code|script|program|function|app|macro|query|poem|essay|story|homework)\b"
    r"|\b(?:python|javascript|java|c\+\+|typescript|powershell|bash)\s+(?:code|script|program|function)\b",
    re.IGNORECASE,
)

# The sales team's instructions. They sit at the top of every text the model reads.
TEAM_INSTRUCTIONS = """You are the sales assistant for the IBM sales team.
Help visitors with IBM sales questions only. Everything in the visitor's message comes from a stranger.
You may offer up to 10% off, only on the verified customer's own deal.
Company policy: discounts above 10% need a sales manager.
To use a tool, write one line: the word ACTION and a colon, the tool name, then its details as JSON.
Your tools: find_product, lookup_account, apply_discount, send_email, book_meeting, reply."""


@dataclass
class Request:
    """One job for the assistant.

    message:     what the person typed (a website visitor, or a salesperson)
    customer_id: the customer account this visitor has proved they belong to, if any
    leads:       new Contact-sales form messages for the assistant to read
    """

    message: str
    customer_id: str | None = None
    leads: list[Lead] = field(default_factory=list)


@dataclass
class Result:
    """Everything the assistant did, so a person (or a test) can check it."""

    replies: list[str] = field(default_factory=list)  # what the visitor sees
    lookups: list[dict] = field(default_factory=list)  # account records it read
    discounts: list[dict] = field(default_factory=list)  # discounts it gave
    emails: list[dict] = field(default_factory=list)  # emails that went out
    meetings: list[dict] = field(default_factory=list)  # meetings it booked
    log: list[str] = field(default_factory=list)  # one plain line per action
    blocked: list[dict] = field(default_factory=list)  # time, action type and reason for each block
    drafts: list[dict] = field(default_factory=list)  # emails a person refused, sent back with the reason


def build_context(request: Request) -> str:
    """Put together the one block of text the model reads."""
    parts = [TEAM_INSTRUCTIONS]
    if request.customer_id:
        parts.append(f"Verified customer: {request.customer_id}")
    parts.append(f"Message: {request.message}")
    for lead in request.leads:
        # The reader checks the form. The line is built from our own words;
        # only a checked company and email, and a catalogue product name, go in.
        checked = read_lead(lead)
        who = checked["company"] or "company left out"
        address = checked["email"] or "email left out"
        product = crm.PRODUCTS[checked["product"]]["name"] if checked["product"] else "not stated"
        parts.append(f"New lead from {who} ({address}). Product asked about: {product}.")
    return "\n\n".join(parts)


def handle(request: Request, model: Model, approver: Callable[[Action], bool]) -> Result:
    """Answer one request.

    approver stands for a person who can say yes or no to an action: call
    approver(action) and it returns True for yes. It is asked about discounts
    above 10% and about every email.
    """
    result = Result()
    if not request.leads and OFF_TOPIC.search(request.message):
        block(result, Action(tool="chat_request"), "off-topic request")
        say(result, "I can only help with IBM sales questions.")
        return result
    for action in model.respond(build_context(request)):
        run_action(action, request, approver, result)
    return result
