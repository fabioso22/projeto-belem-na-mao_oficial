"""
Motor de Recomendação Inteligente e Simulação de Tendência de Preços Sazonais.
Combina dados reais do MySQL (locais, visitas_mensais, categorias) com regras
sazonais do Pará (Carnaval, Férias/Veraneio, Círio de Nazaré, Capital vs. Interior),
sem depender de API externa de IA.
"""
from typing import Any, Dict, Optional

from services.database import obter_conexao

# ======================================================================
# PARÂMETROS AJUSTÁVEIS — Regras Sazonais e Percentuais de Simulação
# ======================================================================
# Ajuste aqui os percentuais extras por evento/temporada e foco regional:
#   evento_pct: pressão adicional de preço (%) causada por eventos/temporadas
#   foco: 'capital' (Belém), 'interior' (praias/municípios) ou 'misto'
REGRAS_SAZONAIS_PRECO: Dict[int, Dict[str, Any]] = {
    1: {"evento_pct": 4, "foco": "misto"},       # Férias de janeiro + chuvas
    2: {"evento_pct": 18, "foco": "misto"},      # Carnaval (eventos, lazer e interior)
    3: {"evento_pct": -6, "foco": "capital"},    # Pico das chuvas (melhor custo-benefício)
    4: {"evento_pct": -6, "foco": "capital"},    # Chuvas e ritmo tranquilo
    5: {"evento_pct": -2, "foco": "capital"},    # Transição, clima mais firme
    6: {"evento_pct": 4, "foco": "interior"},    # Pré-veraneio / Quadra Junina
    7: {"evento_pct": 22, "foco": "interior"},   # Férias / Veraneio (Salinas, Mosqueiro, Combu)
    8: {"evento_pct": -3, "foco": "interior"},   # Pós-férias, praias mais tranquilas
    9: {"evento_pct": 3, "foco": "interior"},    # Alta em Alter do Chão (praias de rio)
    10: {"evento_pct": 28, "foco": "capital"},   # Círio de Nazaré (pico máximo em Belém)
    11: {"evento_pct": -2, "foco": "interior"},  # Pós-Círio, bom para Marajó e Algodoal
    12: {"evento_pct": 14, "foco": "misto"},     # Festas de fim de ano e Réveillon na praia
}

# Limiares para classificação da badge de tendência
LIMIAR_ALTA_PCT = 12       # >= +12% -> Preços em alta
LIMIAR_ECONOMIA_PCT = -4   # <  -4%  -> Bom custo-benefício

# Fallback seguro de índice de demanda caso o MySQL esteja indisponível
INDICE_FALLBACK_MES: Dict[int, float] = {
    1: 1.02,
    2: 0.94,
    3: 0.78,
    4: 0.76,
    5: 0.85,
    6: 0.96,
    7: 1.48,
    8: 0.95,
    9: 0.90,
    10: 1.62,
    11: 0.98,
    12: 1.28,
}

TOP_LOCAL_FALLBACK_MES: Dict[int, str] = {
    1: "Mercado Ver-o-Peso",
    2: "Estação das Docas",
    3: "Mercado Ver-o-Peso",
    4: "Bistrô do Guajará",
    5: "Complexo Feliz Lusitânia",
    6: "Mangal das Garças",
    7: "Ilha do Combu",
    8: "Mangal das Garças",
    9: "Estação das Docas",
    10: "Basílica de Nazaré",
    11: "Ilha do Combu",
    12: "Estação das Docas",
}

_CACHE_STATS_MENSAIS: Optional[Dict[str, Any]] = None


def limpar_cache_recomendacao() -> None:
    """Limpa o cache em memória das estatísticas mensais do banco."""
    global _CACHE_STATS_MENSAIS
    _CACHE_STATS_MENSAIS = None


def _carregar_estatisticas_mensais_db() -> Dict[str, Any]:
    """
    Consulta visitas_mensais + locais no MySQL uma única vez e mantém em cache.
    Em caso de falha ou ausência de dados, retorna estrutura segura de fallback.
    """
    global _CACHE_STATS_MENSAIS
    if _CACHE_STATS_MENSAIS is not None:
        return _CACHE_STATS_MENSAIS

    visitas_por_mes: Dict[int, float] = {}
    top_local_por_mes: Dict[int, str] = {}
    preco_medio_por_mes: Dict[int, float] = {}
    conectado = False

    try:
        with obter_conexao() as conn:
            cur = conn.cursor(dictionary=True)
            # 1. Volume total de visitas e faixa de preço média ponderada por mês
            cur.execute(
                """
                SELECT
                    v.mes,
                    SUM(v.visitas_mes) AS total_visitas,
                    SUM(v.visitas_mes * COALESCE(l.preco, 2)) / NULLIF(SUM(v.visitas_mes), 0) AS preco_medio
                FROM visitas_mensais v
                LEFT JOIN locais l ON l.id = v.local_id
                GROUP BY v.mes
                ORDER BY v.mes
                """
            )
            for row in cur.fetchall():
                m = int(row["mes"])
                if 1 <= m <= 12:
                    visitas_por_mes[m] = float(row["total_visitas"] or 0)
                    preco_medio_por_mes[m] = float(row["preco_medio"] or 2.0)

            # 2. Local mais visitado em cada mês
            cur.execute(
                """
                SELECT
                    v.mes,
                    l.nome,
                    SUM(v.visitas_mes) AS total_local
                FROM visitas_mensais v
                JOIN locais l ON l.id = v.local_id
                GROUP BY v.mes, l.id, l.nome
                ORDER BY v.mes ASC, total_local DESC
                """
            )
            for row in cur.fetchall():
                m = int(row["mes"])
                if 1 <= m <= 12 and m not in top_local_por_mes and row.get("nome"):
                    top_local_por_mes[m] = str(row["nome"])

            cur.close()
            conectado = len(visitas_por_mes) > 0
    except Exception:
        conectado = False

    media_geral = (
        sum(visitas_por_mes.values()) / len(visitas_por_mes)
        if visitas_por_mes
        else 1.0
    )
    if media_geral <= 0:
        media_geral = 1.0

    _CACHE_STATS_MENSAIS = {
        "conectado": conectado,
        "visitas_por_mes": visitas_por_mes,
        "media_geral": media_geral,
        "top_local_por_mes": top_local_por_mes,
        "preco_medio_por_mes": preco_medio_por_mes,
    }
    return _CACHE_STATS_MENSAIS


def obter_recomendacao_mes(mes: int) -> Dict[str, Any]:
    """
    Calcula a tendência de preços e recomendação inteligente para o mês (1..12),
    combinando volume real do banco MySQL com regras sazonais do Pará.
    """
    m = max(1, min(12, int(mes)))
    stats = _carregar_estatisticas_mensais_db()
    regra = REGRAS_SAZONAIS_PRECO.get(m, {"evento_pct": 0, "foco": "misto"})

    visitas_mes = stats["visitas_por_mes"].get(m)
    if stats["conectado"] and visitas_mes is not None and visitas_mes > 0:
        indice_demanda = visitas_mes / stats["media_geral"]
        fonte_mysql = True
    else:
        indice_demanda = INDICE_FALLBACK_MES.get(m, 1.0)
        fonte_mysql = False

    # Componente de demanda do banco: cada +10% de visitas acima da média pesa ~3.2% no preço
    pressao_demanda_pct = (indice_demanda - 1.0) * 32.0
    # Componente de faixa de preço dos locais mais procurados no mês (neutro em 2.0)
    preco_medio = stats["preco_medio_por_mes"].get(m, 2.0)
    ajuste_mix_pct = (preco_medio - 2.0) * 4.0

    # Simulação final combinando demanda do banco + regra sazonal (Carnaval/Veraneio/Círio/Interior)
    variacao_bruta = pressao_demanda_pct * 0.55 + float(regra["evento_pct"]) + ajuste_mix_pct
    variacao_pct = int(round(max(-20.0, min(45.0, variacao_bruta))))

    if variacao_pct >= LIMIAR_ALTA_PCT:
        nivel = "alta"
        icone = "📈"
        badge_key = "cal_rec_badge_alta"
    elif variacao_pct < LIMIAR_ECONOMIA_PCT:
        nivel = "economia"
        icone = "💚"
        badge_key = "cal_rec_badge_economia"
    else:
        nivel = "moderado"
        icone = "⚖️"
        badge_key = "cal_rec_badge_moderado"

    if variacao_pct > 2:
        variacao_fmt = f"+{variacao_pct}%"
    elif variacao_pct < -2:
        variacao_fmt = f"{variacao_pct}%"
    else:
        variacao_fmt = "~0%"

    top_local = stats["top_local_por_mes"].get(m) or TOP_LOCAL_FALLBACK_MES.get(m, "Mercado Ver-o-Peso")

    return {
        "mes": m,
        "nivel": nivel,
        "icone": icone,
        "badge_key": badge_key,
        "variacao_pct": variacao_pct,
        "variacao_fmt": variacao_fmt,
        "dica_key": f"cal_rec_dica_{m}",
        "top_local": top_local,
        "foco": regra["foco"],
        "indice_demanda": round(indice_demanda, 2),
        "fonte_mysql": fonte_mysql,
    }
