import os
import httpx


async def send_event(
    *,
    user_id: str,
    event_type: str,
    item_name: str,
):
    if os.getenv("OASIS_ENABLED", "false").lower() != "true":
        return False, "OASIS integration is disabled."

    events_url = os.getenv("OASIS_EVENTS_URL", "").strip()
    if not events_url:
        return False, "OASIS_EVENTS_URL is missing."

    # OASIS event-source authentication/signing is intentionally configurable.
    # The exact payload/signature must match the Event Source created in your
    # OASIS Admin/Stats API. Do not hard-code credentials in source code.
    payload = {
        "gameId": os.getenv("OASIS_GAME_ID", "learning-demo"),
        "playerId": user_id,
        "eventType": event_type,
        "itemName": item_name,
    }

    headers = {"Content-Type": "application/json"}

    # Placeholder for the event-source signing/auth mechanism configured by
    # your OASIS instance. Keep this in one adapter so it can be changed
    # without touching the LMS code.
    secret = os.getenv("OASIS_EVENT_SOURCE_SECRET", "")
    if secret:
        headers["X-Event-Source-Secret"] = secret

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                events_url,
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
        return True, "OASIS event accepted."
    except Exception as exc:
        return False, f"OASIS call failed: {exc}"
