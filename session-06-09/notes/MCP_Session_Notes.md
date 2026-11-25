# MCP Session Notes: JSON-RPC & Transport Debugging

## 1. What is JSON-RPC?

**RPC = Remote Procedure Call** — calling a function on another process as if it were local.

JSON-RPC is a lightweight standard for formatting these calls as JSON.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "method": "get_weather",
  "params": {"location": "London,uk"},
  "id": 1
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "result": {"temperature_celsius": "15°C"},
  "id": 1
}
```

- `method` → which function to call
- `params` → arguments
- `id` → matches response to request

---

## 2. JSON-RPC vs REST

| | REST | JSON-RPC |
|---|---|---|
| Structure | URLs + HTTP verbs (`GET /weather/london`) | One endpoint, method name inside JSON |
| Mental model | Resources (nouns) | Function calls (verbs) |
| Transport | HTTP only | HTTP, WebSocket, **stdio**, TCP, anything |
| Semantics | GET/POST/PUT/DELETE have meaning | Everything is "call this method" |

**Why MCP uses JSON-RPC, not REST:**
1. **Transport-agnostic** — MCP servers can run over stdio (no HTTP server at all), SSE, or HTTP. REST is tied to HTTP.
2. **Function-call model fits better** — MCP's core actions (call a tool, fetch a resource, trigger a prompt) map naturally to `method` calls, not URL resources.

---

## 3. MCP Transports

| Transport | How it works | When to use |
|---|---|---|
| **stdio** | Client spawns server as a subprocess; communicates via stdin/stdout pipes | Local tools, CLI agents (most common for learning) |
| **SSE / HTTP** | Server runs as a standalone web service on a port | Remote/hosted MCP servers |

**Key rule for stdio:** the client (not the human) starts the server. Never run a stdio MCP server manually in its own terminal — its stdin is meant to receive JSON-RPC messages from the client, not keyboard input.

---

## 4. Common Error: EOF while parsing JSON

```
ERROR: Invalid JSON: EOF while parsing a value at line 2 column 0
input_value='\n'
```

**Root cause:** the server's stdin received something that isn't valid JSON-RPC (e.g., a stray newline from a terminal) instead of a real client-sent message.

**Most common trigger:** running the stdio server standalone in its own terminal, expecting to "start the server first." With stdio transport, that's backwards — only run:

```bash
python client.py   # client spawns server internally
```

Never:
```bash
python server.py   # ❌ don't run this on its own for stdio transport
```

---

## 5. Debugging Tools

- **Add print/logging statements** inside tool functions to trace exactly where execution stops.
- **MCP Inspector** — visual web UI to call tools and see request/response JSON live:
  ```bash
  npx @modelcontextprotocol/inspector python server.py
  ```
  Or pure Python (no Node):
  ```bash
  pip install "mcp[cli]"
  mcp dev server.py
  ```

---

## 6. Quick Debugging Checklist

1. ✅ Test the external API key independently first (`requests.get(...)` in isolation)
2. ✅ Check indentation/syntax — `py_compile` or just try importing the module
3. ✅ Never run a stdio server manually — always launch via client or Inspector
4. ✅ Add debug prints inside tool functions to trace exact failure point
5. ✅ Read the exception type (`HTTPError`, `ConnectionError`, `KeyError`) — it tells you which layer failed: your code, the network, or the external API
