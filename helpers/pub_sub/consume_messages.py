from . pubsub_connection import pubsub

async def consume_messages():
    print("consume messages called")
    try:
        await pubsub.consume_stream()
    except Exception as e:
        print(f"Error fetching messages: {e}")