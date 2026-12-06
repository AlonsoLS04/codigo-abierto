import importlib.util
from pathlib import Path

ruta = Path(__file__).resolve().parent.parent / ".github" / "scripts" / "sincronizar_tablero.py"
spec = importlib.util.spec_from_file_location("sincronizar_tablero", ruta)
tablero = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tablero)


def test_cerrado_va_a_done():
    assert tablero.estado_deseado({"state": "CLOSED", "prs_abiertos": 1}, "Sprint 1") == "Done"


def test_abierto_con_pr_abierto_va_a_in_progress():
    assert tablero.estado_deseado({"state": "OPEN", "prs_abiertos": 1, "milestone": None}, "Sprint 1") == "In Progress"


def test_abierto_en_el_sprint_sin_pr_va_a_todo():
    assert tablero.estado_deseado({"state": "OPEN", "prs_abiertos": 0, "milestone": "Sprint 1"}, "Sprint 1") == "Todo"


def test_abierto_fuera_del_sprint_va_a_backlog():
    assert tablero.estado_deseado({"state": "OPEN", "prs_abiertos": 0, "milestone": "Sprint 2"}, "Sprint 1") == "Backlog"
    assert tablero.estado_deseado({"state": "OPEN", "prs_abiertos": 0, "milestone": None}, None) == "Backlog"


def test_sprint_actual_es_el_abierto_que_termina_antes():
    ms = [{"title": "Sprint 2", "state": "OPEN", "dueOn": "2027-01-03T05:00:00Z"},
          {"title": "Sprint 1", "state": "OPEN", "dueOn": "2026-12-20T05:00:00Z"},
          {"title": "Sprint 0", "state": "CLOSED", "dueOn": "2026-12-01T05:00:00Z"}]
    assert tablero.sprint_actual_de(ms) == "Sprint 1"
    assert tablero.sprint_actual_de([]) is None
