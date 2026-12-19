"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    reply: str
    steps: list[dict]
    tool_results: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    # Internal tracking for routing
    has_tool_calls: bool


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the tool catalog once
    tools = await list_tools(session)
    
    # Define the model node
    async def model_node(state: AgentState) -> AgentState:
        """Call the model with the conversation and tools."""
        result = await call_model(state["conversation"], tools)
        
        # Append the model's Content to the conversation
        state["conversation"].append(result["content"])
        
        # Add the AI step
        state["steps"].append(ai_step(state["ai_calls"] + 1, result))
        
        # Increment counters
        state["ai_calls"] += 1
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Update reply if the model gave text
        if result["text"]:
            state["reply"] = result["text"]
        
        # Track whether tools were requested for routing
        state["has_tool_calls"] = len(result["tool_calls"]) > 0
        
        return state
    
    # Define the tool node
    async def tool_node(state: AgentState) -> AgentState:
        """Call the tools the model requested."""
        # Extract tool calls from the last model Content
        last_content = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_content.parts if part.function_call]
        
        # Call each tool and collect results
        calls_and_results = []
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, dict(call.args), asker_id)
                calls_and_results.append((call, result))
                state["steps"].append(tool_step(call.name, result, time.time() - start))
                state["tool_results"].append({"name": call.name, "data": result})
            except Exception as error:
                calls_and_results.append((call, error))
                state["steps"].append(tool_step(call.name, error, time.time() - start))
                state["tool_results"].append({"name": call.name, "data": error})
        
        # Add the tool reply to the conversation
        state["conversation"].append(tool_reply(calls_and_results))
        
        return state
    
    # Define the routing function
    def route_after_model(state: AgentState) -> str:
        """Route to tools if the model asked for them and we haven't hit the limit."""
        if state["has_tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
            return "tools"
        return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_node)
    graph.add_node("tools", tool_node)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    compiled = graph.compile()
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "tool_results": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "has_tool_calls": False,
    }
    
    # Run the graph
    final_state = await compiled.ainvoke(initial_state)
    
    # Return the result dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
