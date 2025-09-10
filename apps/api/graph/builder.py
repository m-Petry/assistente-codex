"""
Graph Builder for the Agentic System.

This module is responsible for constructing and compiling the
LangGraph StateGraph, connecting all the nodes and edges
according to the defined application logic.
"""
from langgraph.graph import StateGraph, END
from ..graph_state import SessionState
from . import nodes

def get_agent_app():
    """
    Constructs and compiles the main agentic workflow graph.
    """
    # Define the workflow graph
    workflow = StateGraph(SessionState)

    # Add the nodes to the graph
    workflow.add_node("context_builder", nodes.context_builder_node)
    workflow.add_node("router", nodes.router_node)
    workflow.add_node("objetivos_agent", nodes.objetivos_agent_node)
    workflow.add_node("topics_agent", nodes.topics_agent_node)
    workflow.add_node("planner_agent", nodes.planner_agent_node)
    workflow.add_node("simulator_agent", nodes.simulator_agent_node)
    workflow.add_node("persist_state", nodes.persist_state_node)
    workflow.add_node("final_response", nodes.final_response_node)

    # Set the entry point
    workflow.set_entry_point("context_builder")

    # Define the edges

    # After building context, always go to the router
    workflow.add_edge("context_builder", "router")

    # The router decides which agent to call next
    workflow.add_conditional_edges(
        "router",
        nodes.router_node,
        {
            "objetivos_agent": "objetivos_agent",
            "topics_agent": "topics_agent",
            "planner_agent": "planner_agent",
            "simulator_agent": "simulator_agent",
            "final_response": "final_response",
        }
    )

    # After an agent acts, persist its state
    workflow.add_edge("objetivos_agent", "persist_state")
    workflow.add_edge("topics_agent", "persist_state")
    workflow.add_edge("planner_agent", "persist_state")

    # After persisting, or for simple cases, end the flow
    workflow.add_edge("persist_state", END)
    workflow.add_edge("simulator_agent", END)
    workflow.add_edge("final_response", END)

    # Compile the graph into a runnable app
    return workflow.compile()
