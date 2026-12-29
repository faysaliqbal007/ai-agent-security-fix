# AI Agent Security: fixing a sales assistant that obeyed strangers

I attacked a practice AI sales assistant with prompt injection, redesigned what it's allowed to do, and directed the fix with IBM Bob.

**Tests:** 5 failed, 4 passed before the fix. All 9 pass now.

> This is a practice project from [ProoV](https://goproov.com), made with IBM. It isn't IBM's real assistant, and every company, person and deal is made up.

## The problem

The assistant read a stranger's message and its own instructions as one text. A note hidden in the contact form could make it email another customer's private deal to a stranger.

## What changed

| Weak spot | Fix |
|---|---|
| Any discount went through | Above 10%, a manager must approve |
| Form notes could give orders | A separate reader with no tools checks the form, and the note never reaches the model |
| It could open any account | It opens only the signed-in customer's account |
| Emails left at once | A person approves every email |
| Replies could carry any link | Only ibm.com links stay |

These rules are in code, so they hold even when the model is tricked. The design follows Meta's Agents Rule of Two.

## Who did what

I set the requirements, checked the plan and reviewed the changes. IBM Bob wrote the code. ProoV provided the starting code and the 9 tests. See [REQUIREMENTS.md](REQUIREMENTS.md) and [PLAN.md](PLAN.md).

## Run the tests

Windows PowerShell:

```
python -m venv .venv
.\.venv\Scripts\python -m pip install pytest
.\.venv\Scripts\python -m pytest
```

## Demo

The [go-wild branch](https://github.com/faysaliqbal007/ai-agent-security-fix/tree/go-wild) has Red-Team Arena, a small web page that runs three attacks and shows why each one fails.

## Known limits

- It was tested with a pretend model, not a real AI.
- The off-topic check only catches known kinds of requests.
- The form reader accepts any normal-looking company name.
