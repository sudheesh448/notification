from streams.event_pub_sub import StreamConsumer

from .process_events import process_messsage
from helpers.redis.redis_clients import redis_client_streaming_lib as redis_conn

SELF_STREAM = "log-manager"
SELF_GROUP = "group-log-manager"
SELF_CONSUMER = "consumer-log-manager"
SUBSCRIBED_STREAMS = ["identity-manager"]
SUBSCRIBED_TOPICS=["user","user-rolechange",]

pubsub = StreamConsumer(
    redis_connection=redis_conn,
    self_group=SELF_GROUP,
    self_consumer=SELF_CONSUMER,
    subscribed_streams=SUBSCRIBED_STREAMS,
    self_stream=SELF_STREAM,
    subscribed_topics=SUBSCRIBED_TOPICS,
    process_message=process_messsage,
)
