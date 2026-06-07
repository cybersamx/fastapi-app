import os

import uvicorn

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=port,
        # Use 1 worker per container
        workers=1,
        # Disable reload in production
        reload=False,
        log_config=None,
        access_log=True,
    )
