from typing import Annotated, Sequence, TypedDict
from dotenv import load_dotenv
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage, SystemMessage, content
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

load_dotenv()

# This is the global variable to store document content
document_content = ""

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

@tool
def update(content: str) -> str:
    """Update the document content with the new content"""
    global document_content
    document_content = content
    return f"Document content updated! The current document content is: {document_content}"

@tool
def save(filename: str) -> str:
    """Save the document content to a text file and finish the process.

    Args:
        filename: The name of the file to save the document content to
    """

    global document_content

    if not filename.endswith(".txt"):
        filename = f"{filename}.txt"

    try: 
        with open(filename, "w") as file:
            file.write(document_content)
        print(f"Document content saved to {filename}")
        return f"Document content saved to {filename}"
    except Exception as e:
        return f"Error saving document content to {filename}: {e}"

tools = [update, save]

model = ChatOpenAI(model="gpt-4o").bind_tools(tools)

def our_agent(state: AgentState) -> AgentState:
    system_prompt = SystemMessage(content=f"""
    You are Drafter, a helful writing assistant. You are going to help the user update and modify documents.

    - If the user want to update or modify content, use the 'update' tool with the complete updated content.
    - If the user want to save and finish, you need to use the 'save' tool.
    - Make sure to always show the current document state after modifications.

    The current document content is: {document_content}
    """)

    if not state["messages"]:
        user_input = "I'm ready to help you update a document. What would you like to create?"
        user_message = HumanMessage(content=user_input)
    else:
        user_input =  input("\nWhat would you like to do with the document?")
        print(f"\n USER: {user_input}")
        user_message = HumanMessage(content=user_input)

    all_messages = [system_prompt] + list(state["messages"]) + [user_message]

    response = model.invoke(all_messages)

    print(f"\nDRAFTER: {response.content}")
    if hasattr(response, "tool_calls") and response.tool_calls:
        print(f"USING TOOLS: {[tc['name'] for tc in response.tool_calls]}")

    return {"messages" : list(state["messages"]) + [user_message, response]}

def should_continue(state: AgentState) -> bool:
    """ Determine if the agent should continue or end the process"""

    messages = state["messages"]

    if not messages:
        return True

    # This looks for the most recent tool message...
    for message in reversed(messages):
        # ... and checks if this is a ToolMessage resulting from save
        if (isinstance(message, ToolMessage) and
            "saved" in message.content.lower()):
            return False # goes to the end state
    return True

def print_messages(messages):
    """
    Print the messages in a readable format with colors
    """
    if not messages:
        return
    from termcolor import cprint
    for message in messages[-3:]:
        if isinstance(message, ToolMessage):
            cprint(f"\nTOOL RESULT: {message.content}", "green")

graph = StateGraph(AgentState)

graph.add_node("agent", our_agent)
graph.add_node("tools", ToolNode(tools))

graph.set_entry_point("agent")

graph.add_edge("agent", "tools")

graph.add_conditional_edges(
    "tools",
    should_continue,
    {
        True: "agent",
        False: END
    }
)

app = graph.compile()

def run_document_agent():
    print("\n ===== DRAFTER AGENT ===== \n")

    state = {"messages": []}

    for step in app.stream(state, stream_mode="values"):
        if "messages" in step:
            print_messages(step["messages"])
    
    print("\n ===== DRAFTER AGENT ENDED ===== \n")

if __name__ == "__main__":
    run_document_agent()
