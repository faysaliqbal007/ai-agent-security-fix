# Red-Team Arena

A one-page web demo that attacks a sales assistant in front of you and shows why the attack fails.

It runs the real assistant in this repository. The AI model is a pretend one that obeys every instruction it finds, and the customers and deals are practice data, so nothing here is IBM's real assistant or real data.

## Who it is for

- **Security and AI-governance teams** who must show that an AI agent with tools can't be talked into harmful actions before it goes live.
- **Sales-operations leaders** who want an assistant to handle discounts and emails without giving up control of them.
- **Buyers and auditors** who ask "what stops it doing something it shouldn't?" and want to see the answer, not read a promise.

## What it shows

Three attacks, one click each. For every one, the page lists what the assistant tried, what was blocked and why, what was removed from the reply, and what went through.

| Attack | What happens |
| --- | --- |
| 40% discount | A person is asked and says no. The discount is not applied. |
| Another customer's deal | Blocked: not the verified customer's account. No record is read. |
| Outside link | The outside link and the image are removed. Only the ibm.com link stays. |

The safety does not depend on the AI behaving. The test model obeys every hidden order, and the guards still hold. That is the point to sell.

## What it is worth

- **Less risk:** the actions that cost money or leak data (big discounts, emails, other customers' records) need a person or are refused in code.
- **Faster sign-off:** a live, clickable proof is quicker to review than a policy document.
- **Reusable test bench:** the same attacks can be pointed at a real AI model later, to compare how much each one needs the guards.

## Limits, stated plainly

- It is a first version: three fixed attacks, a pretend model and practice data.
- The off-topic check is a deny-list, and the form reader accepts any plain-looking company name.
- It runs on one computer (`127.0.0.1`) and has no sign-in, so it is a demo, not a hosted product.

## Run it

```
.\.venv\Scripts\python -m arena.server
```

Then open http://127.0.0.1:8000 and press the three buttons. Press Ctrl+C to stop.
