# Architecture

```text
                 Browser Dashboard
                        |
                        v
                  FastAPI Backend
                        |
             +----------+----------+
             |                     |
             v                     v
          OASIS                    Novu
       Gamification            Notifications
             |                     |
      +------+-------+       +-----+------+
      |              |       |     |      |
     XP           Badges    In-App Email  Push
```

The key design principle is:

- OASIS owns gamification rules/rewards.
- Novu owns notification workflows/delivery.
- FastAPI is the integration/orchestration layer.
- The LMS frontend does not call OASIS or Novu directly for server-side secrets.

## Example

```text
QUIZ_COMPLETED
      |
      v
   FastAPI
      |
      +------> OASIS
      |          |
      |          +--> +50 XP
      |          +--> Quiz Master badge
      |
      +------> Novu
                 |
                 +--> "You earned 50 XP!"
```

For production, make the event flow idempotent so retries cannot award a reward or send a notification twice.
