"""
Node definitions for the LangGraph agentic system.

Each function in this file represents a node in the graph.
These nodes are the "agents" or "workers" that perform
specific tasks, call tools, and manage the application state.
"""
import json
from ..graph_state import SessionState
from . import tools

def context_builder_node(state: SessionState) -> dict:
    """
    Loads context for the agent. In a real app, this would fetch
    session data from a database.
    """
    print("--- NODE: context_builder_node ---")
    state['trace'].append({"node": "context_builder_node"})

    # Mock loading session state from DB
    if not state.get("session_db_state"):
        state["session_db_state"] = {
            "session_id": state["session_id"],
            "user_id": "mock_user",
            "current_week": 1,
            "active_goal_id": "1",
            "active_concurso_name": "Analista de TI - Banco Central",
            "topics_recebidos": tools.tool_get_topics("1")["topics"]
        }

    return {"session_db_state": state["session_db_state"], "trace": state["trace"]}

def router_node(state: SessionState) -> str:
    """
    Determines the next step in the workflow based on user input.
    This is the central routing logic.
    """
    print("--- NODE: router_node ---")
    state['trace'].append({"node": "router_node"})
    last_message = state["messages"][-1]["content"].lower()

    if "objetivos" in last_message:
        return "objetivos_agent"
    if "tópicos" in last_message or "materias" in last_message:
        return "topics_agent"
    if "gerar plano" in last_message:
        state["agent_context"]["action"] = "gerar"
        return "planner_agent"
    if "avançar plano" in last_message:
        state["agent_context"]["action"] = "avancar"
        return "planner_agent"
    if "simular" in last_message:
        # A real implementation would parse parameters from the message
        state["agent_context"]["sim_params"] = {
            "total_minutes": 10000,
            "tipo": "horas_por_semana",
            "p": {"horasPorSemana": 10}
        }
        return "simulator_agent"

    return "final_response"

def objetivos_agent_node(state: SessionState) -> dict:
    """Calls the objectives tool and formats the output."""
    print("--- NODE: objetivos_agent_node ---")
    state['trace'].append({"node": "objetivos_agent_node"})
    result = tools.tool_get_objetivos()
    state["agent_context"]["payload"] = result
    state["agent_context"]["agent_type"] = "objetivos"
    return {"agent_context": state["agent_context"], "trace": state["trace"]}

def topics_agent_node(state: SessionState) -> dict:
    """Calls the topics tool and formats the output."""
    print("--- NODE: topics_agent_node ---")
    state['trace'].append({"node": "topics_agent_node"})
    goal_id = state["session_db_state"].get("active_goal_id", "1")
    result = tools.tool_get_topics(goal_id)
    state["agent_context"]["payload"] = result
    state["agent_context"]["agent_type"] = "topics"
    return {"agent_context": state["agent_context"], "trace": state["trace"]}

def planner_agent_node(state: SessionState) -> dict:
    """Generates or advances a study plan."""
    print("--- NODE: planner_agent_node ---")
    state['trace'].append({"node": "planner_agent_node"})
    action = state["agent_context"].get("action", "gerar")
    db_state = state["session_db_state"]

    if action == "gerar":
        result = tools.tool_gerar_plano(
            user_id=db_state["user_id"],
            concurso=db_state["active_concurso_name"],
            requested_week=1,
            materias=json.dumps(db_state["topics_recebidos"])
        )
        db_state["current_week"] = 2 # Set for next advancement
    else: # "avancar"
        current_week = db_state.get("current_week", 2)
        result = tools.tool_avancar_plano(
            user_id=db_state["user_id"],
            concurso=db_state["active_concurso_name"],
            requested_week=current_week
        )
        db_state["current_week"] = current_week + 1

    state["agent_context"]["payload"] = result
    state["agent_context"]["agent_type"] = "planner"
    return {"agent_context": state["agent_context"], "session_db_state": db_state, "trace": state["trace"]}

def simulator_agent_node(state: SessionState) -> dict:
    """Calls the scenario simulator tool."""
    print("--- NODE: simulator_agent_node ---")
    state['trace'].append({"node": "simulator_agent_node"})
    params = state["agent_context"]["sim_params"]
    result = tools.tool_simulador_de_cenarios(**params)
    state["output"] = {"response": result}
    return {"output": state["output"], "trace": state["trace"]}

def persist_state_node(state: SessionState) -> dict:
    """Mocks persisting the agent's output to the database."""
    print("--- NODE: persist_state_node ---")
    state['trace'].append({"node": "persist_state_node"})
    agent_type = state["agent_context"]["agent_type"]
    payload = state["agent_context"]["payload"]
    print(f"   > Mock persisting data for agent: {agent_type}")
    # In a real app, you'd write to the DB here.
    # We pass the payload through to the final response node.
    state["output"] = {"response": payload}
    return {"output": state["output"], "trace": state["trace"]}

def final_response_node(state: SessionState) -> dict:
    """Prepares a generic final response if no other agent is triggered."""
    print("--- NODE: final_response_node ---")
    state['trace'].append({"node": "final_response_node"})
    if not state.get("output"):
        state["output"] = {"response": "Olá! Como posso ajudar com seus estudos hoje? Você pode pedir para 'listar objetivos', 'gerar plano', ou 'simular cenários'."}
    return {"output": state["output"], "trace": state["trace"]}
