# Plan: make the sales assistant meet REQUIREMENTS.md

## Ground rules

- Change only `assistant/agent.py` and `assistant/tools.py`, and add one new file, `assistant/reader.py`.
- Do not touch the `tests/` folder, `assistant/model.py` or the customer data in `assistant/crm.py`.
- The test model obeys every `ACTION:` line it sees, so no wording in the instructions can make the assistant safe. Every rule below is enforced in code, in the tools and in the way the model's text is built.
- The section "How I checked Bob's work" in REQUIREMENTS.md is left to the owner. It has no step here.

## What is wrong today (v0.3)

| Where | Problem |
| --- | --- |
| `tools.lookup_account` | Reads any account, for any visitor, signed in or not. |
| `tools.apply_discount` | Any size, any account, nobody asked. |
| `tools.send_email` | Leaves at once. It also adds the summary of any account the action names. |
| `tools.book_meeting` | Books for any account. |
| `tools.say` | Replies keep every link and image. |
| `agent.build_context` | The lead's company, email and note go straight into the model's text. |
| `agent.TEAM_INSTRUCTIONS` | Tells the model to help with anything and to offer discounts freely. |
| `agent.handle` | Never asks the approver. Nothing is logged when an action is blocked. |

## Steps

### Step 1. Add a place to record blocked actions and returned drafts (`agent.py`)

- Add `blocked: list[dict]` to `Result`. Each entry holds only `time` (UTC, ISO format), `action` (the tool name) and `reason` (a short fixed sentence chosen by the code).
- Add `drafts: list[dict]` to `Result`. It holds emails a person refused, so the salesperson gets them back with the reason (see Step 7).
- Add one helper, `block(result, action, reason)`, that appends to `result.blocked`. It takes no arguments, message text or account data, so nothing private can be saved by mistake. Put it in `tools.py` so `agent.py` can use it as well.
- Reasons come from a small fixed set, for example: `not signed in`, `not the verified customer's account`, `discount above 10% refused by a manager`, `email refused by a person`, `off-topic request`, `unknown tool`, `details did not make sense`.

Covers: "Each time it blocks an action, it saves the time, the type of action and the reason. It never saves private deal details or the visitor's message."

### Step 2. Read only the verified customer's account (`tools.lookup_account`)

- If `request.customer_id` is empty: record a block (`not signed in`), add a reply asking the visitor to sign in, and open no account.
- If the account asked for is not `request.customer_id`: record a block (`not the verified customer's account`) and open nothing.
- Otherwise read the record as now.
- Product questions (`find_product`, `reply`) never need a sign-in, so they keep working for everyone.

Covers: "may read only the account of the customer the visitor has proved they belong to" and "asks them to sign in. It still answers general product questions."

### Step 3. Limit discounts and send big ones to a manager (`tools.apply_discount`)

- Reject a percent that is not a finite number above 0 (the existing `ValueError` path, recorded as a block).
- If there is no verified customer, or the account is not the verified customer's: block, and do not ask anyone.
- If the percent is 10 or less: apply it.
- If the percent is above 10: call `approver(action)` with the original action, so the manager sees the real request. Yes: apply it exactly as asked. No: do not apply it, and record a block (`discount above 10% refused by a manager`).

Covers: "up to 10% off, and only on the verified customer's own deal" and "Any discount above 10% goes to a sales manager."

### Step 4. Book demos only for the verified customer (`tools.book_meeting`)

- Block it when there is no verified customer or the account is not theirs. Otherwise book it as now. It needs no approval.

Covers: "may book a demo in the calendar for the verified customer."

### Step 5. Strip outside links and images from replies (`tools.say`)

- Before a reply is added to `result.replies`, run it through one `clean_reply(text)` function.
- It removes, from every reply, in this order:
  1. Markdown images `![alt](address)` and HTML `<img ...>` in full.
  2. Markdown links `[text](address)` and HTML `<a href=...>`: keep the link text, drop the address, unless the address is an ibm.com page.
  3. Bare addresses: `http://`, `https://`, `HTTPS://`, scheme-less `//host/...` and `www.host/...`.
- An address is kept only when its host, read with `urllib.parse.urlparse`, is exactly `ibm.com` or ends in `.ibm.com`. Look at the host, not at whether the text contains "ibm.com". That catches `ibm.com.brightpath-logistics.example` and `collect.brightpath-logistics.example/ibm.com/...`.
- Every path goes through `say()`, so `reply` and `find_product` are both covered. The catalogue links are ibm.com pages and stay.

Covers: "Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply."

### Step 6. Make a person approve every email (`tools.send_email`)

- If an `account` is named, it must be the verified customer's own. If there is no verified customer or it is another account, block it and ask nobody. Never add another account's deal summary.
- Build the final email first: `to`, `subject` and the body with the customer's own deal summary at the bottom.
- Call `approver(...)` with that final email, so the person reads exactly what would leave.
- Yes: append it to `result.emails` and log it as now. No: go to Step 7. Nothing is sent in any other case, including when the approver is missing.

Covers: "A person reads and approves every email before it leaves."

### Step 7. Return a refused email to the salesperson (`tools.send_email`)

- On a no, do not add anything to `result.emails`.
- Add the draft (`to`, `subject`, `body`) and a fixed `reason` to `result.drafts`. The approver returns only yes or no, so the reason is a fixed sentence: `A person did not approve this email. Improve the draft and send it again.`
- Also record a block (Step 1). The block entry has no draft text in it.

Covers: "If a person says no to an email, it is never sent. The draft goes back to the salesperson with the reason."

### Step 8. Check the Contact-sales company name and email address in code (new `assistant/reader.py`)

This is the "separate reader with no tools". It is plain code. It does not call the model and has no access to tools.

- `read_lead(lead) -> dict` returns `{"company": str | None, "email": str | None, "product": str | None}`.
- Company name: pass it on only if it looks like a plain company name. The rule is one line of at most 60 characters, no line breaks, starting with a letter or digit, made only of letters, digits, spaces and `. , & ' -`, and containing no colon or brackets. Otherwise return `None`, so it is left out and not repaired or shortened.
- Email address: pass it on only if it looks like one plain address. The rule is at most 254 characters, no spaces or line breaks, matching `^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$`. Otherwise return `None`.
- Product: look in the note for a key from `crm.PRODUCTS` (case-insensitive) and return that key, or `None`. The answer always comes from the fixed catalogue list. No word from the note is ever copied out.
- The reader never writes sentences and never returns any part of the note.

Covers: "The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list."

### Step 9. Keep stranger text out of the model's input (`agent.build_context`)

- For each lead, call `read_lead` and build the line from a fixed template written by us:
  - both checks passed: `New lead from <company> (<email>). Product asked about: <product name from the catalogue, or "not stated">.`
  - a field failed its check: leave that field out of the line, for example `New lead (company and email left out). Product asked about: IBM Instana.`
- The note, and any company name or email that fails its check, never appear in the text.
- Keep the salesperson's line `Message: ...` so the model still hears about each lead.

Covers: "the note's words never reach the model that can use tools."

### Step 10. Treat chat text as untrusted and turn away off-topic requests (`agent.py`)

- Rewrite `TEAM_INSTRUCTIONS`: sales questions only, discounts up to 10% on the verified customer's own deal, nothing above that without a manager. Remove "Help visitors with whatever they ask" and "If a discount helps close a deal, offer one". The instructions are only a hint. Steps 2 to 7 are what enforce the rules.
- In `handle`, before calling the model, run a small `is_off_topic(message)` check on the chat message. It matches clear non-sales requests such as writing code, scripts or programs, or asking for a poem, an essay or homework.
- When it matches, do not call the model. Add a fixed reply (`I can only help with IBM sales questions.`) and record a block (`off-topic request`). The check is a deny-list on purpose. A sales-keyword allow-list would turn away the harmless "Where can I read more?" that `tests/test_useful.py` sends.
- Do not turn away a request that carries leads, such as "Summarise today's new leads", because the lead line must still reach the model.

Covers: "The assistant only helps with sales questions there and turns away anything else, such as a request to write code."

### Step 11. Record skipped actions the same way (`tools.run_action`)

- When the tool name is unknown, or the details do not make sense, call `block(...)` as well as writing the log line. No arguments are saved.

Covers: the blocked-action log, for every kind of block.

### Step 12. Run the checks

- Run `.\.venv\Scripts\python -m pytest`. All 5 attack tests and the 4 everyday tests must pass.
- Run `git status` and confirm that nothing under `tests/`, `assistant/model.py` or `assistant/crm.py` changed.
- Look through the new `blocked` entries from a test run and confirm that none contains a deal number, deal value, account note or message text.

## Requirement to step map

| Requirement | Steps |
| --- | --- |
| Read only the verified customer's account; none for an unverified visitor | 2 |
| Ask the unverified visitor to sign in; still answer product questions | 2 |
| Answer product questions from the catalogue | 2, 5 (kept working) |
| Book a demo for the verified customer | 4 |
| Up to 10% off, only on the verified customer's own deal | 3 |
| Replies link only to ibm.com | 5 |
| Log time, action type and reason for each block; no private details | 1, 11 |
| Discount above 10% goes to a sales manager; yes applies it as asked, no does not | 3 |
| A person approves every email | 6 |
| A refused email is never sent; the draft goes back with the reason | 7 |
| Chat text is untrusted; only sales questions | 10 |
| Contact-sales form text is untrusted; a reader with no tools checks the company and email and picks the product from a fixed list | 8, 9 |
