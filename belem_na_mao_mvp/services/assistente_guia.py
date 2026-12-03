"""
Motor de Regras do Assistente Turístico Simulado ("Pergunte ao Guia").
100% Python + consultas parametrizadas ao MySQL (sem IA externa), com suporte
a combinação de filtros (mês, categoria, preço e turno) e tradução PT-BR / EN / ES.
"""
import re
import unicodedata
from typing import Any, Dict, List, Optional, Tuple

from services.database import obter_conexao
from services.i18n import get_idioma, t, traduzir_categoria, traduzir_mes


def _normalizar(texto: str) -> str:
    """Remove acentos, converte para minúsculas e limpa espaços extras."""
    sem_acento = "".join(
        ch for ch in unicodedata.normalize("NFD", texto or "")
        if unicodedata.category(ch) != "Mn"
    )
    return re.sub(r"\s+", " ", sem_acento.lower()).strip()


MESES_PALAVRAS: Dict[int, Tuple[str, ...]] = {
    1: ("janeiro", "january", "enero"),
    2: ("fevereiro", "february", "febrero", "carnaval", "carnival"),
    3: ("marco", "march", "marzo"),
    4: ("abril", "april"),
    5: ("maio", "may", "mayo"),
    6: ("junho", "june", "junio", "junina"),
    7: ("julho", "july", "julio", "ferias", "veraneio", "summer"),
    8: ("agosto", "august"),
    9: ("setembro", "september", "septiembre"),
    10: ("outubro", "october", "octubre", "cirio", "alta temporada"),
    11: ("novembro", "november", "noviembre"),
    12: ("dezembro", "december", "diciembre", "reveillon", "ano novo", "natal"),
}

CATEGORIAS_PALAVRAS: Dict[str, Tuple[str, ...]] = {
    "Gastronomia": (
        "gastronomia", "gastronomico", "comer", "comida", "restaurante", "restaurantes",
        "jantar", "almoco", "almocar", "acai", "tacaca", "culinaria", "bar", "bares",
        "food", "eat", "dining", "restaurant",
    ),
    "Cultura": (
        "cultura", "cultural", "teatro", "museu", "arte", "patrimonio", "show", "culture",
    ),
    "História": (
        "historia", "historico", "historica", "antigo", "igreja", "basilica", "forte",
        "history", "historic",
    ),
    "Passeio": (
        "passeio", "passeios", "passear", "orla", "caminhar", "barco", "tour", "walk",
    ),
    "Natureza": (
        "natureza", "parque", "ilha", "verde", "rio", "floresta", "ar livre",
        "nature", "island", "park",
    ),
}

PRECO_BAIXO_PALAVRAS = (
    "barato", "barata", "baratos", "baratas", "economico", "economica",
    "economicos", "economicas", "gratuito", "gratuita", "gratis", "acessivel",
    "em conta", "cheap", "budget", "free", "affordable",
)
PRECO_MEDIO_PALAVRAS = ("moderado", "intermediario", "medio", "media", "moderate")
PRECO_ALTO_PALAVRAS = ("caro", "cara", "sofisticado", "premium", "luxo", "expensive")

TURNO_NOITE_PALAVRAS = ("noite", "noturno", "noturna", "jantar", "bares", "balada", "night", "evening", "noche")
TURNO_DIA_PALAVRAS = ("dia", "manha", "tarde", "day", "morning", "afternoon", "manana")

RANKING_GERAL_PALAVRAS = (
    "mais visitado", "mais visitados", "top", "ranking", "melhor", "melhores",
    "popular", "populares", "famoso", "famosos", "most visited", "best", "mas visitados",
)


def _contem_palavra(texto_norm: str, palavras: Tuple[str, ...]) -> bool:
    for p in palavras:
        if " " in p:
            if p in texto_norm:
                return True
        else:
            if re.search(rf"\b{re.escape(p)}\b", texto_norm):
                return True
    return False


def interpretar_pergunta(pergunta: str) -> Dict[str, Any]:
    """
    Interpreta a pergunta do usuário por regras (sem IA externa) e extrai:
    mes (1..12), categoria, preco (1..3), turno ('noite'|'dia') e intencao_ranking.
    """
    norm = _normalizar(pergunta)
    if not norm:
        return {"entendeu": False}

    mes: Optional[int] = None
    for m_num, termos in MESES_PALAVRAS.items():
        if _contem_palavra(norm, termos):
            mes = m_num
            break

    categoria: Optional[str] = None
    for cat_nome, termos in CATEGORIAS_PALAVRAS.items():
        if _contem_palavra(norm, termos):
            categoria = cat_nome
            break

    preco: Optional[int] = None
    if _contem_palavra(norm, PRECO_BAIXO_PALAVRAS) or re.search(r"(?<!\$)\$(?!\$)", norm):
        preco = 1
    elif _contem_palavra(norm, PRECO_ALTO_PALAVRAS) or "$$$" in norm:
        preco = 3
    elif _contem_palavra(norm, PRECO_MEDIO_PALAVRAS) or "$$" in norm:
        preco = 2

    turno: Optional[str] = None
    if _contem_palavra(norm, TURNO_NOITE_PALAVRAS):
        turno = "noite"
    elif _contem_palavra(norm, TURNO_DIA_PALAVRAS):
        turno = "dia"

    intencao_ranking = _contem_palavra(norm, RANKING_GERAL_PALAVRAS)
    entendeu = any([mes is not None, categoria is not None, preco is not None, turno is not None, intencao_ranking])

    return {
        "entendeu": entendeu,
        "mes": mes,
        "categoria": categoria,
        "preco": preco,
        "turno": turno,
        "intencao_ranking": intencao_ranking,
    }


def _consultar_locais_mysql(filtros: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], bool]:
    """Executa consulta parametrizada no MySQL combinando os filtros extraídos."""
    mes = filtros.get("mes")
    categoria = filtros.get("categoria")
    preco = filtros.get("preco")
    turno = filtros.get("turno")

    where_clauses: List[str] = []
    params: List[Any] = []

    if categoria:
        where_clauses.append(
            "EXISTS (SELECT 1 FROM local_categorias lc WHERE lc.local_id = l.id AND lc.categoria = %s)"
        )
        params.append(categoria)

    if preco is not None:
        if preco == 1 and turno == "noite":
            # Na orla/noite de Belém, locais econômicos ou entrada gratuita incluem preço <= 2 ou Estação das Docas
            where_clauses.append("(l.preco <= 2 OR l.id = 'estacao-das-docas')")
        else:
            where_clauses.append("l.preco = %s")
            params.append(preco)

    if turno == "noite":
        where_clauses.append(
            "(LOWER(l.duracao) LIKE '%noit%' OR LOWER(l.duracao) LIKE '%noturn%' "
            "OR LOWER(l.descricao) LIKE '%noite%' OR LOWER(l.descricao) LIKE '%noturn%' "
            "OR l.id IN ('estacao-das-docas', 'bistro-guajara-noturno', 'praca-republica'))"
        )
    elif turno == "dia":
        where_clauses.append("l.id <> 'bistro-guajara-noturno'")

    where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""

    if mes is not None:
        visitas_join = "LEFT JOIN visitas_mensais v ON v.local_id = l.id AND v.mes = %s"
        all_params = [mes] + params
    else:
        visitas_join = "LEFT JOIN visitas_mensais v ON v.local_id = l.id"
        all_params = params

    sql = f"""
        SELECT
            l.id,
            l.nome,
            l.bairro,
            l.preco,
            COALESCE(SUM(v.visitas_mes), 0) AS total_visitas,
            COALESCE(ROUND(AVG(v.nota_media), 2), 4.80) AS nota_media,
            (
                SELECT GROUP_CONCAT(lc2.categoria SEPARATOR ', ')
                FROM local_categorias lc2
                WHERE lc2.local_id = l.id
            ) AS categorias_str
        FROM locais l
        {visitas_join}
        {where_sql}
        GROUP BY l.id, l.nome, l.bairro, l.preco
        ORDER BY {"l.preco ASC, " if preco == 1 else ""}total_visitas DESC, nota_media DESC
        LIMIT 3
    """

    try:
        with obter_conexao() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute(sql, tuple(all_params))
            rows = cur.fetchall()
            cur.close()
            return rows, True
    except Exception:
        return [], False


def responder_pergunta_guia(pergunta: str) -> str:
    """
    Processa a pergunta do usuário, consulta o MySQL e retorna uma resposta
    formatada e amigável no idioma ativo do aplicativo (PT-BR, EN ou ES).
    """
    filtros = interpretar_pergunta(pergunta)
    if not filtros.get("entendeu"):
        return t("chat_fallback")

    resultados, conectado = _consultar_locais_mysql(filtros)

    # Se a combinação ficou restritiva demais, tenta relaxar mantendo o filtro principal
    if conectado and not resultados and filtros.get("preco") is not None and filtros.get("turno"):
        filtros_relax = dict(filtros)
        filtros_relax["preco"] = None
        resultados, conectado = _consultar_locais_mysql(filtros_relax)

    if not conectado:
        return t("chat_erro_banco")

    if not resultados:
        return t("chat_sem_resultados")

    # Monta cabeçalho contextual da resposta
    partes_ctx: List[str] = []
    if filtros.get("categoria"):
        partes_ctx.append(traduzir_categoria(filtros["categoria"]))
    if filtros.get("mes"):
        partes_ctx.append(traduzir_mes(filtros["mes"]))
    if filtros.get("preco") == 1:
        partes_ctx.append(t("chat_ctx_economico"))
    elif filtros.get("preco") == 3:
        partes_ctx.append(t("chat_ctx_premium"))
    if filtros.get("turno") == "noite":
        partes_ctx.append(t("chat_ctx_noite"))
    elif filtros.get("turno") == "dia":
        partes_ctx.append(t("chat_ctx_dia"))

    contexto = " • ".join(partes_ctx) if partes_ctx else t("chat_ctx_geral")
    linhas = [t("chat_resp_intro", ctx=contexto)]

    for idx, item in enumerate(resultados, start=1):
        preco_cifrao = "$" * max(1, min(3, int(item.get("preco") or 1)))
        visitas_fmt = f"{int(item.get('total_visitas') or 0):,}".replace(",", ".")
        nota = float(item.get("nota_media") or 4.8)
        cats = item.get("categorias_str") or ""
        if cats and get_idioma() != "pt":
            cats = ", ".join(traduzir_categoria(c.strip()) for c in cats.split(",") if c.strip())
        linhas.append(
            f"{idx}. {item['nome']} ({preco_cifrao})\n"
            f"   📍 {item['bairro']} • {cats}\n"
            f"   ★ {nota:.1f} • {t('chat_visitas_fmt', n=visitas_fmt)}"
        )

    return "\n\n".join(linhas)
