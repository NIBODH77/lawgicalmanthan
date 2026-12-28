import asyncio
import sys

import uvicorn


def _selector_loop_factory():
    if sys.platform == "win32":
        return asyncio.SelectorEventLoop()
    return asyncio.new_event_loop()


if __name__ == "__main__":
    config = uvicorn.Config(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
    )
    server = uvicorn.Server(config)
    with asyncio.Runner(loop_factory=_selector_loop_factory) as runner:
        runner.run(server.serve())
