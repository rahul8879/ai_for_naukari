# here I will build the agent using Langgraph 
# Build the agent using CrewAI --then connect to your mcp server
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import asyncio

from langchain_mcp_adapters.tools import load_mcp_tools

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import AnyMessage, add_messages
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import tools_condition, ToolNode
from typing import Annotated, List
from typing_extensions import TypedDict
from dotenv import load_dotenv
load_dotenv()
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

# step 1 : MCP server configurations ??

server_params = StdioServerParameters(
    command="python",
    args = ["weather_server.py"]
)


# Step 2 : Lets defien the agent
class State(TypedDict):
    messages: Annotated[List[AnyMessage], add_messages]

async def create_graph(session):
    tools = await load_mcp_tools(session)
    llm = ChatOpenAI(model="gpt-4o-mini")
    llm_with_tools = llm.bind_tools(tools)
    # Prompt template with user/assistant chat only
    prompt_template = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful assistant that uses tools to get the current weather for a location."),
        MessagesPlaceholder("messages")
    ])
    chat_llm = prompt_template | llm_with_tools
    def chat_node(state: State) -> State:
        state["messages"] = chat_llm.invoke({"messages": state["messages"]})
        return state
      # Build LangGraph with tool routing
    graph = StateGraph(State)
    graph.add_node("chat_node", chat_node)
    graph.add_node("tool_node", ToolNode(tools=tools))
    graph.add_edge(START, "chat_node")
    graph.add_conditional_edges("chat_node", tools_condition, {
        "tools": "tool_node",
        "__end__": END
    })
    graph.add_edge("tool_node", "chat_node")

    return graph.compile(checkpointer=MemorySaver())



async def main():
    """
    1. Connection to the MCP server
    2. Intilization the client session for tool use
    3. Creating the agent with langgraph
    4. pass your query and get the the reponse from agent
    
    """
    async with stdio_client(server_params) as (read,write):
        # read: async reader to receive messages from MCP server
        # write: async writer to send messages to MCP server
        async with ClientSession(read,write) as session:
            await session.initialize()
            agent = await create_graph(session)
            print("Weather MCP agent is ready.")

            while True:
                user_input = input("\nYou: ").strip()
                if user_input.lower() in {"exit", "quit", "q"}:
                    # Break out of the while loop, ending the conversation
                    break
                try:
                    response = await agent.ainvoke({"messages": user_input},
                                                   config={
                            "configurable": { "thread_id": "weather-session"
                            }})
                    
                    print("AI:", response["messages"][-1].content)
                                                   

                except Exception as e:
                    print("error",e)


            
if __name__ == "__main__":
    asyncio.run(main())

        
