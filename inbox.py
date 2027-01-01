"""Sends messages and anonymous view counts to the owner's private Google Sheet.

The address comes from the Streamlit secrets. Without it nothing is sent and the form is hidden.
"""

import re
import threading

import requests
import streamlit as st

EMAIL = re.compile(r"[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]{2,}")
MAX_MESSAGES = 3  # per visit


def address() -> str | None:
    try:
        return dict(st.secrets.get("inbox", {})).get("url")
    except FileNotFoundError:
        return None


def post(url: str, data: dict) -> bool:
    try:
        return requests.post(url, json=data, timeout=20).json().get("ok") is True
    except (requests.RequestException, ValueError, AttributeError):
        return False


def track(visit: str, source: str | None, lang: str, item: str) -> None:
    """Count one view of a section or a project, once per visit, without delaying the page."""
    url = address()
    seen = st.session_state.setdefault("seen", set())
    if not url or item in seen:
        return
    seen.add(item)
    source = source if source and re.fullmatch(r"[\w-]{1,30}", source) else "direct"
    data = {"kind": "view", "visit": visit, "source": source, "lang": lang, "item": item}
    threading.Thread(target=post, args=(url, data), daemon=True).start()


def clean_link(link: str) -> str | None:
    """The link with https:// when it is missing, or None when it is not a web address."""
    link = link.strip()
    if link and "://" not in link:
        link = f"https://{link}"
    return link if not link or re.fullmatch(r"https?://[^\s/]+\.[^\s]+", link) else None


def problems(form: dict) -> list[str]:
    """Names of the fields that need fixing."""
    found = [field for field in ("name", "message") if not form[field].strip()]
    email, phone = form["email"].strip(), form["phone"].strip()
    if not email and not phone:
        found.append("reply")
    if email and not EMAIL.fullmatch(email):
        found.append("email")
    if phone and not (re.fullmatch(r"[\d\s()+-]+", phone) and 7 <= len(re.sub(r"\D", "", phone)) <= 15):
        found.append("phone")
    if clean_link(form["link"]) is None:
        found.append("link")
    return found
