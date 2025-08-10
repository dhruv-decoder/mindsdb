from collections import OrderedDict
from mindsdb.integrations.libs.const import HANDLER_CONNECTION_ARG_TYPE as ARG_TYPE

connection_args = OrderedDict(
    api_url={
        "type": ARG_TYPE.STR,
        "description": "Base API URL (e.g., https://api.xyz.com)",
        "required": True,
        "label": "API URL",
    },
    auth_token={
        "type": ARG_TYPE.PWD,
        "description": "Authentication token for API access",
        "required": True,
        "label": "Auth Token",
        "secret": True
    },
    default_location={
        "type": ARG_TYPE.STR,
        "description": "Default folder location on server",
        "required": False,
        "label": "Default Location",
    },
    max_objects={
        "type": ARG_TYPE.INT,
        "description": "Maximum number of objects to return per request",
        "required": False,
        "label": "Max Objects",
    },
)

connection_args_example = OrderedDict(
    api_url="https://api.xyz.com",
    auth_token="your_auth_token_here",
    default_location="/home/user/documents",
    max_objects=10
)