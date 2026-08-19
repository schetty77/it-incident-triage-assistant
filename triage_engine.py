"""Explainable incident classification and routing for the support triage app.

This module deliberately uses transparent, local keyword scoring rather than an
external AI API. It is suitable for a portfolio prototype and easy to audit.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Iterable


@dataclass(frozen=True)
class IncidentCategory:
    name: str
    icon: str
    keywords: tuple[str, ...]
    team: str
    steps: tuple[str, ...]
    questions: tuple[str, ...]


CATEGORIES = (
    IncidentCategory(
        "Network connectivity", "🌐",
        ("internet", "network", "connection", "offline", "ethernet", "lan", "cannot connect", "no access", "website"),
        "Network Operations", ("Check that the network cable is firmly connected or reconnect to the approved Wi-Fi.", "Try one known website and note whether the issue affects other devices.", "Record any error message, location, and the time the issue began."),
        ("Does the problem affect one device or several?", "Are you on Wi-Fi or a cable connection?"),
    ),
    IncidentCategory(
        "Wi-Fi access", "📶",
        ("wifi", "wi-fi", "wireless", "ssid", "signal", "hotspot", "won't connect", "cannot join"),
        "Network Operations", ("Turn Wi-Fi off and back on, then reconnect to the approved network.", "Confirm airplane mode is off and move closer to an approved access point.", "Do not share or reset network passwords; report the exact error instead."),
        ("Can you see the network name in the available networks list?", "Does the issue happen in one area or everywhere?"),
    ),
    IncidentCategory(
        "VPN / remote access", "🔐",
        ("vpn", "remote access", "remote desktop", "rdp", "tunnel", "home office", "offsite"),
        "Remote Access Support", ("Confirm your normal internet connection works before starting the VPN.", "Close the VPN client fully and reopen it once.", "Never send passwords, one-time codes, or screenshots containing them."),
        ("What is the VPN client error message?", "Can you access the internet without the VPN?"),
    ),
    IncidentCategory(
        "Account or password", "👤",
        ("password", "login", "log in", "sign in", "locked", "account", "mfa", "verification code", "forgot"),
        "Identity & Access Management", ("Use the approved password-reset portal if available.", "Check Caps Lock and the correct account name.", "Do not share a password or one-time verification code with anyone."),
        ("What system are you trying to access?", "Do you see an incorrect-password or account-locked message?"),
    ),
    IncidentCategory(
        "Email or collaboration", "✉️",
        ("email", "outlook", "mailbox", "teams", "calendar", "meeting", "attachment", "sharepoint"),
        "Collaboration Support", ("Refresh the application and check whether the web version behaves the same way.", "Confirm whether the problem affects sending, receiving, or opening messages.", "Do not forward suspicious attachments or links."),
        ("Which service is affected and what error do you see?", "Does it affect only one message or the whole mailbox?"),
    ),
    IncidentCategory(
        "Device or performance", "💻",
        ("slow", "frozen", "freeze", "crash", "blue screen", "laptop", "printer", "keyboard", "screen", "battery"),
        "End-User Computing", ("Save your work where possible and restart the affected application once.", "Check power, cables, and docking connections.", "Note the device asset tag and any error shown before restarting the whole device."),
        ("What device and application are affected?", "When did the performance issue begin?"),
    ),
    IncidentCategory(
        "Security concern", "🛡️",
        ("phishing", "scam", "malware", "virus", "ransomware", "suspicious", "hacked", "breach", "stolen", "lost device"),
        "Security Operations", ("Stop interacting with the suspicious message, link, or attachment.", "If you entered credentials on a suspicious page, change the password through the approved portal.", "Report the message or device immediately; do not delete evidence unless instructed."),
        ("Did you click a link, open an attachment, or enter credentials?", "What is the sender address, device, and approximate time?"),
    ),
)

SECURITY_TERMS = {"phishing", "scam", "malware", "virus", "ransomware", "hacked", "breach", "stolen", "lost device"}
CRITICAL_TERMS = {"all users", "everyone", "entire office", "company wide", "company-wide", "outage", "down", "data loss", "ransomware", "breach"}
HIGH_TERMS = {"cannot work", "can't work", "urgent", "locked", "vpn", "payment", "pos", "point of sale", "server"}


@dataclass(frozen=True)
class TriageResult:
    category: IncidentCategory
    priority: str
    confidence: int
    matched_terms: tuple[str, ...]
    summary: str
    next_steps: tuple[str, ...]
    questions: tuple[str, ...]
    safety_note: str | None


def normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def terms_present(text: str, terms: Iterable[str]) -> list[str]:
    return [term for term in terms if term in text]


def priority_for(text: str, category: str) -> str:
    critical = terms_present(text, CRITICAL_TERMS)
    high = terms_present(text, HIGH_TERMS)
    if category == "Security concern" or critical:
        return "P1 — Critical"
    if high:
        return "P2 — High"
    if category in {"Network connectivity", "VPN / remote access", "Account or password"}:
        return "P2 — High"
    return "P3 — Normal"


def triage(description: str, impact: str = "One person", location: str = "") -> TriageResult:
    text = normalise(" ".join((description, impact, location)))
    scored: list[tuple[int, IncidentCategory, list[str]]] = []
    for category in CATEGORIES:
        matches = terms_present(text, category.keywords)
        scored.append((len(matches), category, matches))
    score, category, matches = max(scored, key=lambda item: item[0])
    if score == 0:
        category = IncidentCategory(
            "General IT request", "🧰", (), "IT Service Desk",
            ("Capture the exact error message and the time it occurred.", "State which device, service, or application is affected.", "Avoid sharing passwords, verification codes, or sensitive customer information."),
            ("What were you trying to do when the issue occurred?", "How many people are affected?"),
        )
        matches = []
    if impact in {"A team", "Multiple sites"} and category.name != "Security concern":
        priority = "P1 — Critical" if impact == "Multiple sites" else "P2 — High"
    else:
        priority = priority_for(text, category.name)
    confidence = min(96, 48 + score * 16) if score else 35
    summary = f"{category.name} incident affecting {impact.lower()}."
    safety_note = None
    if category.name == "Security concern":
        safety_note = "Security reports should be escalated immediately. Do not include passwords, one-time codes, or customer payment data in a ticket."
    return TriageResult(category, priority, confidence, tuple(matches), summary, category.steps, category.questions, safety_note)
