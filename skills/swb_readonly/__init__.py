"""Read-only client for the shinywhitebox.com SWB HTTP API."""

from swb_readonly.client import SWBAPIError, SWBReadonlyClient

__all__ = ["SWBAPIError", "SWBReadonlyClient", "__version__"]

__version__ = "0.1.0"
