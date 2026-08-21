from backend import state


async def process_event(event_type: str, item_name: str):
    # Local state is intentionally available as a fallback/demo view.
    # In the real OASIS-enabled flow, OASIS should be the authoritative
    # gamification engine and this local calculation should be replaced
    # by the reward data returned/observed from OASIS.
    return state.apply_event(event_type, item_name)
