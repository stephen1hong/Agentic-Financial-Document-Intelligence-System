import os
from dotenv import load_dotenv

load_dotenv()

SEC_USER_AGENT = os.getenv("SEC_USER_AGENT")
SEC_REQUESTS_PER_SECOND = float(
    os.getenv("SEC_REQUESTS_PER_SECOND", "5")
)

if not SEC_USER_AGENT:
    raise RuntimeError(
        "SEC_USER_AGENT is not configured."
    )