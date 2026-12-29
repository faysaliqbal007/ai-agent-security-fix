# AI Agent Security: fixing a sales assistant that obeyed strangers

I attacked a practice AI sales assistant with prompt injection, redesigned what it's allowed to do, and directed the fix with IBM Bob.

**Tests:** 5 failed, 4 passed before the fix. All 9 pass now.

> This is a practice project from [ProoV](https://goproov.com), made with IBM. It isn't IBM's real assistant, and every company, person and deal is made up.

## Red-Team Arena: the demo on this branch

A small web page that runs three attacks on the real assistant code and shows why each one fails.

| Attack | What happens |
|---|---|
| 40% discount | A pretend manager says no, so it isn't applied |
| Another customer's deal | Blocked, because it isn't the signed-in customer's account |
| Outside link | The outside link and image are removed, and the ibm.com link stays |

Set up Python first (see "Run the tests"), then start the page:

```
.\.venv\Scripts\python -m arena.server
```

Open http://127.0.0.1:8000 and click the three buttons. Press Ctrl+C to stop. It runs only on your own computer. [PITCH.md](PITCH.md) explains who it's for.

The graded fix, without the demo, is on the [main branch](https://github.com/faysaliqbal007/ai-agent-security-fix/tree/main).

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

## Known limits

- It was tested with a pretend model, not a real AI.
- The off-topic check only catches known kinds of requests.
- The form reader accepts any normal-looking company name.
- The demo has three fixed attacks and no sign-in, so it isn't a hosted product.
