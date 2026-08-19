# IT Incident Triage Assistant

An **explainable, local support-triage prototype** built with Python and Streamlit. It helps a service desk classify a reported incident, estimate priority, route it to an appropriate support team, and provide safe first actions.

> **Portfolio demo:** this is a transparent rule-based decision-support tool, not a replacement for an IT service desk, security team, or incident-management process.

![IT Incident Triage Assistant preview](screenshots/triage-preview.svg)

## Example triage results

### VPN / remote-access incident![VPN triage result](screenshots/vpn-triage-result.png)(screenshots/vpn-triage-incident.png)

### Suspected phising incident![Security triage result](screemshots/security-triage-result.png)

## Why this project

Support teams lose time when incident reports arrive without a category, impact assessment, or the details needed for routing. This prototype demonstrates a small, auditable workflow that turns a plain-language description into a structured triage note.

## Features

- Categorises common IT incidents: network, Wi-Fi, VPN, account access, email/collaboration, devices, and security concerns
- Uses impact and incident keywords to suggest a **P1, P2, or P3** priority
- Routes the incident to a proposed support team
- Suggests safe first actions and clarifying questions
- Provides special safety guidance for suspected security incidents
- Shows matched terms and a confidence estimate so the decision is explainable
- Downloads a structured triage note for a help-desk ticket
- Runs locally: no external AI API, account, or incident data collection

## Tech stack

- Python 3
- Streamlit
- Rule-based text classification
- `unittest`

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Streamlit displays a local URL, normally `http://localhost:8501`.

## Test

```bash
python -m unittest discover -s tests -v
```

## Example scenario

**Report**

> The VPN client says authentication failed. I am working from home and cannot access the shared drive.

**Suggested triage**

- Category: VPN / remote access
- Priority: P2 — High
- Route: Remote Access Support
- First action: confirm normal internet access before restarting the VPN client

## Explainability and limitations

The classification engine is deliberately simple: it scores visible keywords against defined categories and adjusts priority based on the reported impact. The matching terms are shown to the user. This makes the recommendation easy to inspect but means it does not understand every phrasing or situation.

In a production version, the next steps would be controlled test data, expert-approved playbooks, ticket-system integration, authentication, audit logs, and privacy/security review. Suspected security incidents must always be handled through an organisation's approved process.

## Project structure

```text
.
├── app.py                    # Streamlit interface
├── triage_engine.py          # Explainable classification and priority logic
├── tests/
│   └── test_triage_engine.py # Automated test cases
├── screenshots/
├── requirements.txt
└── README.md
```

## Skills demonstrated

Python · Streamlit · rule-based classification · IT incident prioritisation · secure-support awareness · explainable decision support · automated testing · technical documentation

## Author

**Suniel Chetty** — BSc Computer Science student  
[GitHub](https://github.com/schetty77) · [LinkedIn](https://www.linkedin.com/in/suniel-chetty-311422253)
