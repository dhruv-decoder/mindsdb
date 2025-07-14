from collections import OrderedDict
from mindsdb.integrations.libs.const import HANDLER_CONNECTION_ARG_TYPE as ARG_TYPE

connection_args = OrderedDict(
    base_url={
        "type": ARG_TYPE.STR,
        "description": "Base URL of the CRM API server (e.g., https://api.xyz.com)",
        "required": True,
        "label": "Base URL",
    },
    auth_token={
        "type": ARG_TYPE.PWD,
        "description": "Authentication token for the CRM API",
        "required": True,
        "label": "Auth Token",
        "secret": True
    },
    timeout={
        "type": ARG_TYPE.INT,
        "description": "Request timeout in seconds",
        "required": False,
        "label": "Timeout",
        "default": 30
    },
    verify_ssl={
        "type": ARG_TYPE.BOOL,
        "description": "Verify SSL certificates",
        "required": False,
        "label": "Verify SSL",
        "default": True
    }
)

connection_args_example = OrderedDict(
    base_url="http://localhost:5000",  # For testing
    auth_token="test_token_123",
    timeout=30,
    verify_ssl=False  # For local testing
)
