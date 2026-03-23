import logging
import os

import uvicorn


def main() -> None:
    # Basic logging config (honors UVICORN log level but ensures our module logs are visible)
    level = os.environ.get("LOG_LEVEL", "INFO").upper()
    logging.basicConfig(
        level=getattr(logging, level, logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    uvicorn.run(
        "websocket_bridge.app:app",
        host="0.0.0.0",
        port=8080,
        reload=False,
        workers=1,
        log_level="info",
    )


if __name__ == "__main__":
    main()
