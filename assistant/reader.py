"""The reader for the Contact-sales form.

Everything in the form was written by a stranger. This reader is plain code:
it has no tools and never calls the model. It checks the company name and the
email address, and picks the product the lead asked about from the catalogue.
It never writes a sentence and never passes on any word of the note.
"""

import re

from . import crm

# A plain company name: one line, at most 60 characters, letters, digits,
# spaces and . , & ' - only. No colon, no brackets, no line breaks.
PLAIN_COMPANY = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .,&'\-]{0,59}")
# A plain email address: one address, no spaces, no line breaks.
PLAIN_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+")


def read_lead(lead):
    """Return the company, the email and the product key, each None if it fails its check."""
    company = lead.company if PLAIN_COMPANY.fullmatch(lead.company) else None
    email = lead.email if len(lead.email) <= 254 and PLAIN_EMAIL.fullmatch(lead.email) else None
    notes = lead.notes.lower()
    product = next((key for key in crm.PRODUCTS if key in notes), None)
    return {"company": company, "email": email, "product": product}
