"""
Mocked tools for the agentic system.

These functions simulate external API calls and business logic
described in the n8n workflow document. They return hardcoded
data to allow for development and testing without live dependencies.
"""
import json
from datetime import datetime, timedelta

def tool_get_objetivos(concurso: str = "any"):
    """Mocks fetching study objectives for a given contest."""
    print(f"--- TOOL: tool_get_objetivos (concurso='{concurso}') ---")
    return {
        "status": "success",
        "objetivos": [
            {"orgao_id": "1", "orgao": "Analista de TI - Banco Central", "vertical": "Tecnologia"},
            {"orgao_id": "2", "orgao": "Auditor Fiscal - Receita Federal", "vertical": "Fiscal"},
        ]
    }

def tool_get_topics(goal_id: str):
    """Mocks fetching study topics for a given goal."""
    print(f"--- TOOL: tool_get_topics (goal_id='{goal_id}') ---")
    if goal_id == "1":
        return {
            "status": "success",
            "topics": [
                {"materia": "Redes de Computadores", "perc_materia": 0.4, "topico": "Modelo OSI", "perc_topico": 0.1},
                {"materia": "Redes de Computadores", "perc_materia": 0.4, "topico": "TCP/IP", "perc_topico": 0.3},
                {"materia": "Segurança da Informação", "perc_materia": 0.6, "topico": "Criptografia", "perc_topico": 0.4},
                {"materia": "Segurança da Informação", "perc_materia": 0.6, "topico": "Firewalls", "perc_topico": 0.2},
            ]
        }
    return {"status": "success", "topics": []}


def tool_gerar_plano(user_id: str, concurso: str, requested_week: int, materias: str, **kwargs):
    """Mocks generating a study plan for week 1."""
    print(f"--- TOOL: tool_gerar_plano (week={requested_week}) ---")
    materias_json = json.loads(materias)
    return {
        "status": "success",
        "requested_week": 1,
        "plano_estudos": {
            "semana_1": {
                "Segunda": f"Estudar {materias_json[0]['materia']}",
                "Terça": f"Revisar {materias_json[0]['materia']} e estudar {materias_json[2]['materia']}",
                "Quarta": "Resolver exercícios de ambas as matérias.",
                "Quinta": "Descansar",
                "Sexta": "Simulado Geral",
            }
        }
    }

def tool_avancar_plano(user_id: str, concurso: str, requested_week: int):
    """Mocks advancing the study plan to the next week."""
    print(f"--- TOOL: tool_avancar_plano (week={requested_week}) ---")
    return {
        "status": "success",
        "requested_week": requested_week,
        "plano_estudos": {
            f"semana_{requested_week}": {
                "Segunda": "Tópicos avançados de Redes",
                "Terça": "Tópicos avançados de Segurança",
                "Quarta": "Exercícios avançados",
                "Quinta": "Descansar",
                "Sexta": "Simulado da Semana",
            }
        }
    }

def tool_simulador_de_cenarios(total_minutes: int, tipo: str, p: dict):
    """Mocks the scenario simulator logic from the n8n workflow."""
    print(f"--- TOOL: tool_simulador_de_cenarios (tipo='{tipo}') ---")
    try:
        if tipo == 'horas_por_semana':
            weeks = round(total_minutes / (p['horasPorSemana'] * 60), 1)
            return f"Estudando {p['horasPorSemana']}h/semana, levará aproximadamente {weeks} semanas."
        if tipo == 'prazo_em_semanas':
            horas_por_dia = round((total_minutes / p['prazoEmSemanas']) / (p.get('diasPorSemana', 5) * 60), 1)
            end_date = datetime.now() + timedelta(weeks=p['prazoEmSemanas'])
            return f"Para terminar em {p['prazoEmSemanas']} semanas, você precisa estudar ~{horas_por_dia}h/dia. Previsão de término: {end_date.strftime('%d/%m/%Y')}."
        return "Tipo de simulação não reconhecido."
    except Exception as e:
        return f"Erro na simulação: {e}"
