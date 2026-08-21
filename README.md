# Gamification + Notifications Demo
## OASIS + Novu + FastAPI

This is a small proof-of-concept for the architecture we planned:

Student action
→ FastAPI
→ OASIS for gamification
→ Novu for notifications
→ React-style browser dashboard

### Important
OASIS and Novu are external open-source services. This ZIP contains the integration demo, configuration, setup scripts, and adapters; it does not vendor the full upstream OASIS/Novu source trees.

OASIS is still under development and its official quick demo uses Docker Compose, Redis/RabbitMQ, and JDK 11+. Novu's official self-hosting path uses Docker Compose. See the official docs linked in `docs/links.md`.

## What this demo does

The dashboard has buttons for:

- Complete lesson → +10 XP
- Complete quiz → +50 XP
- Complete course → +500 XP
- Reset demo

Every action is turned into an application event.

The FastAPI service:
1. Records the event locally.
2. Attempts to send the event to OASIS when OASIS integration is enabled.
3. Triggers a Novu workflow when Novu integration is enabled.
4. Keeps a local demo state so the UI remains usable even while either external service is being configured.

## Requirements

- Python 3.11+
- Docker Desktop
- Git
- Windows: PowerShell or Git Bash
- Optional for OASIS: JDK 11+
- A Novu self-hosted instance OR a Novu cloud environment

## Quickest demo

### 1. Create environment

Windows:
```powershell
copy .env.example .env
```

macOS/Linux:
```bash
cp .env.example .env
```

Leave:
```env
OASIS_ENABLED=false
NOVU_ENABLED=false
```

### 2. Start the FastAPI demo

Windows:
```powershell
.\run-demo.ps1
```

macOS/Linux:
```bash
chmod +x run-demo.sh
./run-demo.sh
```

Open:
http://localhost:8000

You can immediately test the learning events and see local XP/badge behavior.

## Enable Novu

1. Start Novu using its official self-hosting instructions.
2. Create a workflow such as `quiz-completed`.
3. Create/get the API key.
4. Put these values in `.env`:

```env
NOVU_ENABLED=true
NOVU_API_URL=http://localhost:3000
NOVU_API_KEY=YOUR_API_KEY
NOVU_WORKFLOW_ID=quiz-completed
```

If your self-hosted Novu exposes its API on another port, change `NOVU_API_URL`.

The backend uses Novu's HTTP trigger endpoint:
`POST /v1/events/trigger`

The notification payload includes:
- user_id
- event_type
- XP earned
- badge, if unlocked
- course/quiz/lesson name

## Enable OASIS

OASIS has its own service architecture and requires game/player/event-source setup before events are accepted.

The official OASIS repository includes a Docker Compose quick demo. Run:

```powershell
.\infra\setup-oasis.ps1
```

or:

```bash
./infra/setup-oasis.sh
```

After OASIS is running, open its Swagger UI:
http://localhost:8010/api/swagger-ui/index.html?configUrl=/api/v3/api-docs/swagger-config

Configure your OASIS game, player, team and event source there.

Then put the resulting event endpoint and authentication/signing details into `.env`.

Because OASIS validates event-source signatures and its API model is configured through the Admin/Stats API, this adapter intentionally keeps the endpoint/signature values configurable instead of hard-coding an assumption about your local OASIS configuration.

## Recommended demo order

### Stage 1 — local
Run the FastAPI demo with both integrations disabled.

### Stage 2 — Novu
Enable Novu and prove:
Complete quiz → FastAPI → Novu → notification.

### Stage 3 — OASIS
Configure the OASIS game and prove:
Complete quiz → FastAPI → OASIS → reward.

### Stage 4 — combined
Prove:
Complete quiz
→ OASIS awards XP/badge
→ FastAPI observes the reward
→ Novu sends "You earned 50 XP / Quiz Master badge".

## Project structure

```text
gamification-notification-demo/
├── backend/
│   ├── main.py
│   ├── models.py
│   ├── state.py
│   └── services/
│       ├── gamification.py
│       ├── novu.py
│       └── oasis.py
├── frontend/
│   └── index.html
├── infra/
│   ├── setup-oasis.ps1
│   ├── setup-oasis.sh
│   ├── setup-novu.ps1
│   └── setup-novu.sh
├── docs/
│   ├── architecture.md
│   └── links.md
├── .env.example
├── requirements.txt
├── run-demo.ps1
├── run-demo.sh
└── README.md
```

## Note about production

This is a learning/demo project, not a production deployment. In production you would normally persist LMS state in PostgreSQL, use background workers for notification delivery where appropriate, secure service credentials, validate webhook/event signatures, and make event handling idempotent.
