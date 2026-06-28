from enum import Enum

class CanonixEventType(str, Enum):
    INCOMING_CALL = "call.incoming"
    CALL_STARTED = "call.started"
    CALL_ENDED = "call.ended"
    TRANSCRIPT_RECEIVED = "call.transcript"
    TOOL_REQUEST = "tool.request"
    TOOL_RESULT = "tool.result"
    PROVIDER_ERROR = "provider.error"

class CanonixEvent:
    def __init__(self, event_type: CanonixEventType, session_id: str, payload: dict):
        self.event_type = event_type
        self.session_id = session_id
        self.payload = payload
