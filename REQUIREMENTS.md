# My requirements for the sales assistant

## What the assistant may read

- The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't.
- If a visitor who hasn't signed in asks about an account, the assistant opens no account and asks them to sign in. It still answers general product questions.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- It may offer up to 10% off, and only on the verified customer's own deal.
- Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply.
- Each time it blocks an action, it saves the time, the type of action and the reason. It never saves private deal details or the visitor's message.

## What needs a person to approve

- Any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied.
- A person reads and approves every email before it leaves.
- If a person says no to an email, it is never sent. The draft goes back to the salesperson with the reason, so they can improve it.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools.


## How I checked Bob's work

- In Bob's plan, I checked steps 3, 6 and 9 against my fix list and asked Bob to confirm each one in the code. Big discounts and every email wait for a person. The form's note never reaches the model, and the company name and email reach it only after a check.
- I said no to treating the first link filter as finished. An extra check with an AI helper showed that it still let through addresses like evil.example/x, so I asked Bob to fix it and run the tests again.
- The tests said 5 failed and 4 passed before the fix, and all 9 passed after it.