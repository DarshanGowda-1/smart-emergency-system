Channels + Redis setup

This project includes optional WebSocket support via Django Channels.

Development (already configured):
- Uses an in-memory channel layer (configured in `smart_emergency/settings.py`).
- No additional services required for basic testing.

Production / multi-process:
1. Install Redis and `channels-redis`:

   pip install channels-redis

2. Set `REDIS_URL` (env var) to your Redis instance, e.g.: `redis://127.0.0.1:6379/0`.

3. Uncomment the `CHANNEL_LAYERS` Redis block in `smart_emergency/settings.py` (search for "Optional Redis-backed channel layer").

4. Use an ASGI server such as Daphne or Uvicorn to serve the project.

   pip install daphne
   daphne -p 8000 smart_emergency.asgi:application

Notes:
- The in-memory layer is fine for local development but will not work across multiple processes or machines.
- For production, secure Redis and configure authentication as required.
