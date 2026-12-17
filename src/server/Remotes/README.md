# Remotes

This is the only folder that may use `OnServerEvent` or `OnServerInvoke`. `lune run check` enforces it.

Each handler checks the type, range, ownership and rate of what the client sent, then calls a server module to do the work.
