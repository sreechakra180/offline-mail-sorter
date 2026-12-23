"""Write a reply draft. Nothing is sent: a person reads the draft first."""


def draft(message, note):
    name = message["name"].split()[0]
    if note is None:
        return f"Hello {name},\n\nThank you for your message. A colleague will read it and answer you soon.\n"
    return f"Hello {name},\n\nThank you for your message. {note['text']}\n\nDoes this answer your question?\n"
