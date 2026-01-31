from enum import StrEnum


class ProcessingStatus(StrEnum):
    uploaded = "uploaded"
    pending = "pending"
    processed = "processed"
    error = "error"
