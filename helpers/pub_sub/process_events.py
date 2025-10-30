"""This module contains the code that is to process the events broadcasted by Redis."""

from typing import Any, Callable

async def process_messsage(raw_messages, redis_conn):
    """This function is responsible for reading raw messages braodcasted by Redis and
    pass it to the necessary handler, if present.
    """
    # print(f"Raw Message: {raw_messages}")

    message = raw_messages.get("message", {})
    topic = message.get("topic")
    subtopic = message.get("subtopic")

    
    # Mapping of (topic, subtopic) to corresponding handler function
    handlers: dict[tuple[str, str], Callable[[Any, Any], None]] = {
        # ("user", "created"): map_user,
    }

    handler = handlers.get((topic, subtopic))
    if handler:
        handler(raw_messages, redis_conn)
    else:
        consumer_group = raw_messages.get("consumer_group")
        message_id = raw_messages.get("message_id")
        stream = raw_messages.get("stream")
        redis_conn.xack(stream, consumer_group, message_id)
        print("Unprocessed Message has been acknowledged.")
