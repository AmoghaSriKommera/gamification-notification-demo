import os
import httpx


async def trigger_notification(
    *,
    user_id: str,
    event_type: str,
    item_name: str,
    xp: int,
    badges: list[str],
):
    """
    Trigger a Novu workflow for a subscriber.

    The application event is mapped to a Novu workflow:
        LESSON_COMPLETED      -> lesson-completed
        QUIZ_COMPLETED        -> quiz-completed
        ASSIGNMENT_SUBMITTED  -> assignment-submitted
        BADGE_EARNED          -> badge-earned
        COURSE_COMPLETED      -> course-completed
        STREAK_ACHIEVED       -> streak-achieved
    """

    # ---------------------------------------------------------
    # 1. Check whether Novu is enabled
    # ---------------------------------------------------------
    if os.getenv("NOVU_ENABLED", "false").lower() != "true":
        return False, "Novu integration is disabled."

    # ---------------------------------------------------------
    # 2. Read Novu configuration
    # ---------------------------------------------------------
    api_url = os.getenv(
        "NOVU_API_URL",
        "http://localhost:3000"
    ).rstrip("/")

    api_key = os.getenv("NOVU_API_KEY", "").strip()

    if not api_key:
        return False, "NOVU_API_KEY is missing."

    # ---------------------------------------------------------
    # 3. Map application event -> Novu workflow
    # ---------------------------------------------------------
    workflow_map = {
        "LESSON_COMPLETED": "lesson-completed",
        "QUIZ_COMPLETED": "quiz-completed",
        "ASSIGNMENT_SUBMITTED": "assignment-submitted",
        "BADGE_EARNED": "badge-earned",
        "COURSE_COMPLETED": "course-completed",
        "STREAK_ACHIEVED": "streak-achieved",
    }

    workflow_id = workflow_map.get(event_type)

    if not workflow_id:
        return (
            False,
            f"No Novu workflow configured for event '{event_type}'."
        )

    # ---------------------------------------------------------
    # 4. Build the payload sent to Novu
    # ---------------------------------------------------------
    payload = {
        "event_type": event_type,
        "item_name": item_name,
        "xp_earned": xp,
        "badges": badges,
    }

    # Event-specific fields
    if event_type == "ASSIGNMENT_SUBMITTED":
        payload["assignment_name"] = item_name
        payload["status"] = "submitted"

    elif event_type == "LESSON_COMPLETED":
        payload["lesson_name"] = item_name

    elif event_type == "BADGE_EARNED":
        payload["badge_name"] = item_name

    elif event_type == "COURSE_COMPLETED":
        payload["course_name"] = item_name

    elif event_type == "STREAK_ACHIEVED":
        payload["streak_days"] = 7

    # ---------------------------------------------------------
    # 5. Build Novu trigger request
    # ---------------------------------------------------------
    request_body = {
        "name": workflow_id,
        "to": {
            "subscriberId": user_id,
        },
        "payload": payload,
    }

    # ---------------------------------------------------------
    # 6. Send request to Novu
    # ---------------------------------------------------------
    url = f"{api_url}/v1/events/trigger"

    try:
        async with httpx.AsyncClient(timeout=10) as client:

            response = await client.post(
                url,
                headers={
                    "Authorization": f"ApiKey {api_key}",
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
                json=request_body,
            )

        # -----------------------------------------------------
        # 7. DEBUG OUTPUT
        # -----------------------------------------------------
        print()
        print("=" * 50)
        print("NOVU REQUEST")
        print("=" * 50)

        print("URL:")
        print(url)

        print()
        print("Workflow:")
        print(workflow_id)

        print()
        print("Subscriber:")
        print(user_id)

        print()
        print("Payload:")
        print(payload)

        print()
        print("Full request body:")
        print(request_body)

        print()
        print("=" * 50)
        print("NOVU RESPONSE")
        print("=" * 50)

        print("Status:")
        print(response.status_code)

        print()
        print("Response:")
        print(response.text)

        print("=" * 50)
        print()

        # -----------------------------------------------------
        # 8. Handle Novu errors
        # -----------------------------------------------------
        if response.is_error:
            return (
                False,
                f"Novu returned HTTP {response.status_code}: "
                f"{response.text}"
            )

        # -----------------------------------------------------
        # 9. Parse successful response
        # -----------------------------------------------------
        try:
            response_data = response.json()
        except Exception:
            response_data = {}

        status = response_data.get("status")

        if status and status != "processed":
            return (
                False,
                f"Novu accepted the request but returned status "
                f"'{status}': {response.text}"
            )

        return (
            True,
            f"Novu workflow '{workflow_id}' triggered successfully."
        )

    except httpx.RequestError as exc:
        return (
            False,
            f"Could not connect to Novu at {url}: {exc}"
        )

    except Exception as exc:
        return (
            False,
            f"Novu call failed: {type(exc).__name__}: {exc}"
        )


# =============================================================
# FCM DEVICE TOKEN REGISTRATION
# =============================================================

async def register_fcm_token(
    *,
    user_id: str,
    token: str,
):
    """
    Register an FCM device/browser token with a Novu subscriber.

    Example:

        user_id = "student-1"
        token = "<FCM browser token>"

    Novu will associate the token with that subscriber so that
    Push workflows can deliver notifications to this browser.
    """

    # ---------------------------------------------------------
    # 1. Check whether Novu is enabled
    # ---------------------------------------------------------
    if os.getenv("NOVU_ENABLED", "false").lower() != "true":
        return False, "Novu integration is disabled."

    # ---------------------------------------------------------
    # 2. Read Novu configuration
    # ---------------------------------------------------------
    api_url = os.getenv(
        "NOVU_API_URL",
        "http://localhost:3000"
    ).rstrip("/")

    api_key = os.getenv("NOVU_API_KEY", "").strip()

    if not api_key:
        return False, "NOVU_API_KEY is missing."

    # ---------------------------------------------------------
    # 3. Validate token
    # ---------------------------------------------------------
    token = token.strip()

    if not token:
        return False, "FCM token is empty."

    # ---------------------------------------------------------
    # 4. Novu subscriber credentials endpoint
    # ---------------------------------------------------------
    url = f"{api_url}/v1/subscribers/{user_id}/credentials"

    request_body = {
        "providerId": "fcm",
        "credentials": {
            "deviceTokens": [
                token
            ]
        }
    }

    # ---------------------------------------------------------
    # 5. Send token to Novu
    # ---------------------------------------------------------
    try:
        async with httpx.AsyncClient(timeout=10) as client:

            response = await client.patch(
                url,
                headers={
                    "Authorization": f"ApiKey {api_key}",
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
                json=request_body,
            )

        # -----------------------------------------------------
        # DEBUG OUTPUT
        # -----------------------------------------------------
        print()
        print("=" * 50)
        print("FCM TOKEN REGISTRATION")
        print("=" * 50)

        print("Subscriber:")
        print(user_id)

        print()
        print("URL:")
        print(url)

        print()
        print("Provider:")
        print("fcm")

        print()
        print("Response status:")
        print(response.status_code)

        print()
        print("Response:")
        print(response.text)

        print("=" * 50)
        print()

        # -----------------------------------------------------
        # Handle errors
        # -----------------------------------------------------
        if response.is_error:
            return (
                False,
                f"Novu FCM registration returned HTTP "
                f"{response.status_code}: {response.text}"
            )

        return (
            True,
            f"FCM token registered successfully for subscriber "
            f"'{user_id}'."
        )

    except httpx.RequestError as exc:
        return (
            False,
            f"Could not connect to Novu while registering FCM token: "
            f"{exc}"
        )

    except Exception as exc:
        return (
            False,
            f"FCM registration failed: "
            f"{type(exc).__name__}: {exc}"
        )