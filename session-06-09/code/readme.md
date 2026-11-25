# step 1 : you need to install all the ibraries 
python -m pip install "mcp[cli]>=1.24,<2" requests openai python-dotenv langgraph langchain-openai langchain-core langchain-mcp-adapters typing-extensions

# step 2 : Define your MCP tool using FastMCP 
# step 3 : Test your tool before you connect it with your Agent 
(. Using MCP inspector we test our tool)
npx -y @modelcontextprotocol/inspector@v1-latest python weather_server.py


# step 4 : Define your agent and run it with belo wquery
Example queries:

```text
What is the current weather in Mumbai, India?
Give me a 3-day weather forecast for Delhi, India.
Compare the current weather in Mumbai and Delhi.
```