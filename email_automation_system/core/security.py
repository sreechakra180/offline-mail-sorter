"""Hide personal data before it reaches a log or the screen."""
import re


def mask(text):
    text = re.sub(r"([\w.])[\w.+-]*@([\w-]+\.[\w.-]+)", r"\1***@\2", text)
    return re.sub(r"\b\d(?:[ -]?\d){9,15}\b", "[number]", text)
