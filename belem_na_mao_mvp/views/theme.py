"""
Design System e Tokens Visuais do BelémNaMão
Inspirado nas diretrizes modernas do Tailwind CSS e Material Symbols:
Cores profundas inspiradas no Guajará, Açaí amazônico, verdes da floresta e interfaces limpas.
Suporte nativo a Modo Claro e Modo Escuro.
"""
import math
from pathlib import Path
import tkinter as tk
from typing import Dict, Tuple, Optional
import customtkinter as ctk
from PIL import Image, ImageColor, ImageDraw, ImageEnhance, ImageFilter, ImageFont

# ======================================================================
# Paleta de Cores (Tuplas para suporte automático a Modo Claro e Modo Escuro)
# ======================================================================
PRIMARY = ("#EA580C", "#ff5c38")               # Laranja quente vibrante
PRIMARY_BTN = ("#ff5c38", "#ff5c38")           # Botão de ação primária
PRIMARY_HOVER = ("#e04824", "#e04824")         # Hover primário
PRIMARY_CONTAINER = ("#161b2a", "#161b2a")     # Container de destaque escuro
PRIMARY_SOFT = ("#FFF1EE", "#24191e")          # Suave quente para badges e acentos
ON_PRIMARY_CONTAINER = ("#7990B4", "#94A3B8")  # Texto suave sobre container escuro

SECONDARY = ("#EA580C", "#ff784e")             # Laranja quente suave / Acento regional
SECONDARY_HOVER = ("#C2410C", "#e04824")       # Hover do acento
SECONDARY_CONTAINER = ("#FD829B", "#E0657F")   # Açaí claro
SECONDARY_FIXED = ("#FFD9DE", "#40131F")       # Rosa / Açaí pastel para badges
ON_SECONDARY_FIXED = ("#400014", "#FFD9DE")    # Texto sobre badge pastel

TERTIARY = ("#047857", "#059669")              # Verde Floresta Amazônica acessível
TERTIARY_CONTAINER = ("#065F46", "#065F46")    # Container verde com texto branco
TERTIARY_FIXED = ("#D1FAE5", "#064E3B")        # Menta claro / Esmeralda escuro para status positivo
ON_TERTIARY_FIXED = ("#065F46", "#34D399")     # Alto contraste: esmeralda escuro no claro / esmeralda vibrante no escuro
ON_TERTIARY_VARIANT = ("#047857", "#6EE7B7")   # Verde legível em ambos os temas

BG = ("#F8FAFC", "#0e1321")                    # Fundo geral harmônico claro (#F8FAFC) / Azul-noite profundo
PANEL = ("#FFFFFF", "#161b2a")                 # Cartões brancos (#FFFFFF) / Glass escuro
PANEL_SUBTLE = ("#F1F5F9", "#131a2c")          # Painel elevado / fundo secundário
LINE = ("#E2E8F0", "#263044")                  # Bordas sutis padronizadas (#E2E8F0 / #263044)
LINE_LIGHT = ("#EEF2F6", "#1e293b")            # Linhas ultrafinas

# Tokens do tema Glassmorphism / Acentos principais
ACCENT_ORANGE = ("#ff5c38", "#ff5c38")         # CTA laranja quente vibrante
ACCENT_ORANGE_HOVER = ("#e04824", "#e04824")   # Hover do CTA laranja
ACCENT_ORANGE_SOFT = ("#EA580C", "#ff784e")    # Destaque tipográfico quente
ACCENT_CYAN = ("#0284C7", "#38bdf8")           # Azul/ciano de destaque
NAV_BG = ("#FFFFFF", "#0b101d")                # Barra superior / rodapé em modo escuro
CARD_GLASS = ("#FFFFFF", "#161b2a")            # Superfície dos cards glassmorphism
CARD_GLASS_HOVER = ("#F8FAFC", "#1d2438")      # Estado hover dos cards
TAG_DARK_BG = ("#F1F5F9", "#0e1321")           # Pílulas/tags internas dos cards

# Tipografia e Contrastes Aperfeiçoados (Light Mode #0F172A/#475569 e Dark Mode #FFFFFF/#CBD5E1)
TEXT = ("#0F172A", "#FFFFFF")                  # Texto principal
TEXT_TITLE = ("#0F172A", "#FFFFFF")            # Títulos de página e cards
TEXT_EXPLORAR = ("#0F172A", "#FFFFFF")         # Alto contraste na tela Explorar
TEXT_BRAND = ("#0369A1", "#38BDF8")            # Azul celeste vibrante
TEXT_KPI = ("#0284C7", "#38BDF8")              # Valores numéricos dos KPIs
TEXT_MUTED = ("#475569", "#CBD5E1")            # Textos secundários legíveis em ambos os temas
TEXT_LIGHT = ("#64748B", "#94A3B8")            # Placeholders e textos auxiliares

# Botões Secundários Padronizados (Glassmorphism)
BTN_SECONDARY_BG = ("#FFFFFF", "#161b2a")
BTN_SECONDARY_HOVER = ("#F1F5F9", "#1d2438")
BTN_SECONDARY_BORDER = ("#CBD5E1", "#263044")
BTN_SECONDARY_TEXT = ("#0F172A", "#FFFFFF")
SEG_SELECTED_BG = ("#ff5c38", "#ff5c38")       # Fundo selecionado do SegmentedButton em laranja quente

# Tags e Badges Padronizadas
TAG_BG = ("#F1F5F9", "#0e1321")
TAG_BORDER = ("#E2E8F0", "#263044")
TAG_TEXT = ("#0369A1", "#38bdf8")

AMBER = "#F59E0B"                               # Estrelas de avaliação e destaques solares
SUCCESS = "#10B981"                             # Sucesso / confirmado
ERROR = "#EF4444"                               # Erro / alerta

FONT_TITULO = "Plus Jakarta Sans"
FONT_CORPO = "Inter"
FONT_FAMILY = FONT_CORPO
_FONTES_REGISTRADAS = False

# ======================================================================
# Categorias e Metadados
# ======================================================================
# Tamanho de exibição (em pixels) dos ícones de categoria na tela inicial (recomendado: 20 a 26)
TAMANHO_ICONE_CATEGORIA = 24

# Dimensões padrão dos cards Cinema / Apple TV da tela inicial (em pixels; ajustam-se dinamicamente ao tamanho da janela)
CARD_CINEMA_LARGURA = 440
CARD_CINEMA_ALTURA = 245
CARD_CINEMA_RAIO = 20

CATEGORIAS_INFO = {
    "Gastronomia": {
        "emoji": "🍴",
        "icone": "gastronomia",
        "cor_bg": ("#FEF3EB", "#2D1A10"),
        "cor_texto": ("#9A3412", "#FDBA74"),
        "desc": "Sabores paraenses, açaí e tucupi",
        "qtd": 16
    },
    "Cultura": {
        "emoji": "🏛",
        "icone": "cultura",
        "cor_bg": ("#EFF4FF", "#162238"),
        "cor_texto": ("#1E40AF", "#93C5FD"),
        "desc": "Arte, museus e arquitetura nobre",
        "qtd": 11
    },
    "História": {
        "emoji": "📜",
        "icone": "historia",
        "cor_bg": ("#FEF9C3", "#2C2607"),
        "cor_texto": ("#854D0E", "#FDE047"),
        "desc": "Marco zero 1616 e ciclo da borracha",
        "qtd": 9
    },
    "Natureza": {
        "emoji": "🌿",
        "icone": "natureza",
        "cor_bg": ("#ECFDF5", "#0B2B1E"),
        "cor_texto": ("#065F46", "#6EE7B7"),
        "desc": "Parques, mangueiras e fauna fluvial",
        "qtd": 7
    },
    "Passeio": {
        "emoji": "🧭",
        "icone": "passeio",
        "cor_bg": ("#F0F9FF", "#11293B"),
        "cor_texto": ("#0369A1", "#7DD3FC"),
        "desc": "Orla, docas e travessias nas ilhas",
        "qtd": 5
    },
}

HOME_CATEGORIAS_CARDS = [
    {
        "key": "gastronomia",
        "slug": "gastronomia",
        "emoji": "🍴",
        "filtro_categoria": "Gastronomia",
        "filtro_texto": "",
        "titulo_i18n": "Gastronomia",
        "desc_pt": "Sabores paraenses, açaí e tucupi",
        "tags": ["Tacacá", "Peixe Frito"],
        "cor_bg": ("#FEF3EB", "#2b1d14"),
        "cor_borda": ("#FED7AA", "#6b3d1e"),
        "cor_hover_borda": ("#F59E0B", "#f59e0b"),
        "cor_tag_texto": ("#B45309", "#f59e0b"),
    },
    {
        "key": "cultura",
        "slug": "cultura",
        "emoji": "🏛",
        "filtro_categoria": "Cultura",
        "filtro_texto": "",
        "titulo_i18n": "Cultura",
        "desc_pt": "Arte, museus e arquitetura nobre",
        "tags": ["Theatro da Paz", "MAM"],
        "cor_bg": ("#EFF6FF", "#12243b"),
        "cor_borda": ("#BFDBFE", "#1e4976"),
        "cor_hover_borda": ("#0284C7", "#38bdf8"),
        "cor_tag_texto": ("#0369A1", "#38bdf8"),
    },
    {
        "key": "historia",
        "slug": "historia",
        "emoji": "📜",
        "filtro_categoria": "História",
        "filtro_texto": "",
        "titulo_i18n": "História",
        "desc_pt": "Marco zero 1616 e ciclo da borracha",
        "tags": ["Forte Presépio", "Cidade Velha"],
        "cor_bg": ("#FEF9C3", "#2b2210"),
        "cor_borda": ("#FDE68A", "#694a1c"),
        "cor_hover_borda": ("#D97706", "#fb923c"),
        "cor_tag_texto": ("#B45309", "#fbbf24"),
    },
    {
        "key": "natureza",
        "slug": "natureza",
        "emoji": "🌿",
        "filtro_categoria": "Natureza",
        "filtro_texto": "",
        "titulo_i18n": "Natureza",
        "desc_pt": "Mangal, túneis de mangueiras e fauna fluvial",
        "tags": ["Mangal", "Bosque"],
        "cor_bg": ("#ECFDF5", "#0d2922"),
        "cor_borda": ("#A7F3D0", "#165947"),
        "cor_hover_borda": ("#059669", "#34d399"),
        "cor_tag_texto": ("#047857", "#34d399"),
    },
    {
        "key": "passeio",
        "slug": "passeio",
        "emoji": "🧭",
        "filtro_categoria": "Passeio",
        "filtro_texto": "",
        "titulo_pt": "Passeio & Ilhas",
        "desc_pt": "Travessias de popopô para o Combu e orla",
        "tags": ["Ilha do Combu", "Barco"],
        "cor_bg": ("#F0F9FF", "#11253a"),
        "cor_borda": ("#BAE6FD", "#1c4a75"),
        "cor_hover_borda": ("#0284C7", "#38bdf8"),
        "cor_tag_texto": ("#0369A1", "#38bdf8"),
    },
    {
        "key": "eventos",
        "slug": "eventos",
        "emoji": "🎶",
        "filtro_categoria": "Todas",
        "filtro_texto": "noturno",
        "titulo_pt": "Eventos & Noite",
        "desc_pt": "Shows, carimbó e experiências locais",
        "tags": ["Carimbó Vivo", "Bares da Orla"],
        "cor_bg": ("#FFF1F2", "#2f191c"),
        "cor_borda": ("#FECDD3", "#7a3228"),
        "cor_hover_borda": ("#EA580C", "#ff5c38"),
        "cor_tag_texto": ("#C2410C", "#ff784e"),
    },
]

# ======================================================================
# Helpers Tipográficos (Plus Jakarta Sans para Títulos + Inter para Corpo)
# ======================================================================
def registrar_fontes() -> bool:
    """Registra os arquivos .ttf de Plus Jakarta Sans e Inter no FontManager do CustomTkinter."""
    global _FONTES_REGISTRADAS
    if _FONTES_REGISTRADAS:
        return True
    pasta_fontes = Path(__file__).resolve().parents[1] / "assets" / "fonts"
    if not pasta_fontes.is_dir():
        return False
    font_manager = getattr(ctk, "FontManager", None)
    if font_manager is None or not hasattr(font_manager, "load_font"):
        return False
    carregou = False
    for arquivo in sorted(pasta_fontes.glob("*.ttf")):
        try:
            if font_manager.load_font(str(arquivo)):
                carregou = True
        except Exception:
            pass
    _FONTES_REGISTRADAS = True
    return carregou


def aplicar_icone_janela(janela) -> None:
    """Aplica o ícone oficial do BelémNaMão na barra de título e de tarefas (Windows)."""
    caminho_ico = Path(__file__).resolve().parents[1] / "assets" / "belem_na_mao.ico"
    if not caminho_ico.is_file():
        return

    def _aplicar():
        try:
            if janela.winfo_exists():
                janela.iconbitmap(str(caminho_ico))
        except Exception:
            pass

    _aplicar()
    try:
        janela.after(250, _aplicar)
    except Exception:
        pass


def fonte_titulo(size: int = 20, weight: str = "bold") -> ctk.CTkFont:
    """Retorna fonte Plus Jakarta Sans para títulos, cabeçalhos e marca."""
    registrar_fontes()
    return ctk.CTkFont(family=FONT_TITULO, size=size, weight=weight)


def fonte(size: int = 14, weight: str = "normal") -> ctk.CTkFont:
    """Retorna fonte Inter para textos, botões, horários, tags e subtítulos."""
    registrar_fontes()
    return ctk.CTkFont(family=FONT_CORPO, size=size, weight=weight)


# ======================================================================
# Gerenciamento e Cache de Imagens em Alta Performance (Multi-Janela Seguro)
# ======================================================================
_CACHE_PIL_IMAGENS: Dict[Tuple[str, int, int, int, bool, bool, bool], Image.Image] = {}
_CACHE_CTK_IMAGENS: Dict[Tuple[str, int, int, int, bool, bool, bool], ctk.CTkImage] = {}
_CACHE_PIL_ICONES: Dict[str, Tuple[Image.Image, Image.Image]] = {}
_CACHE_CTK_ICONES: Dict[Tuple[str, int], ctk.CTkImage] = {}
_CACHE_PIL_CINEMA_RAW: Dict[str, Image.Image] = {}
_CACHE_PIL_CINEMA_FINAL: Dict[Tuple[str, str, str, Tuple[str, ...], str, str, int, int, bool], Image.Image] = {}
_CACHE_CTK_CINEMA: Dict[Tuple[str, str, str, Tuple[str, ...], str, str, int, int, bool], ctk.CTkImage] = {}
_CACHE_PIL_FUNDO: Dict[Tuple[int, int, str], Image.Image] = {}
_CACHE_PIL_BOTAO: Dict[Tuple[str, int, int, bool, bool, str, int], Image.Image] = {}
_CACHE_PIL_GLASS: Dict[Tuple[int, int, int, bool, str, str, bool], Image.Image] = {}
_CACHE_PIL_ACAO: Dict[Tuple[str, int, int, str, bool, str, int], Image.Image] = {}
_CACHE_PIL_EXPLORAR: Dict[Tuple[str, str, str, float, str, int, int, bool, str], Image.Image] = {}
_CACHE_PIL_PARADA: Dict[Tuple[str, str, str, str, str, int, int, bool, str], Image.Image] = {}
_CACHE_PIL_DESTAQUE_HOME: Dict[Tuple[str, str, str, str, int, int, bool, str, int], Image.Image] = {}
_CACHE_PIL_CAL3D: Dict[str, Image.Image] = {}
_CACHE_PIL_CAL_PREVIEW: Dict[Tuple[int, str, str, int, int, str, str], Image.Image] = {}
_CACHE_CTK_CAL3D: Dict[Tuple[str, int, int], ctk.CTkImage] = {}
_CACHE_CTK_CAL_PREVIEW: Dict[Tuple[int, str, str, int, int, str, str], ctk.CTkImage] = {}
_CACHE_CTK_BOTAO: Dict[Tuple[str, int, int, str, bool, str, int], ctk.CTkImage] = {}
_ULTIMO_ROOT_ID: Optional[int] = None


def limpar_cache_imagens_tk() -> None:
    """Limpa o cache de CTkImage ao encerrar uma janela Tk, mantendo o cache PIL puro."""
    global _ULTIMO_ROOT_ID
    _CACHE_CTK_IMAGENS.clear()
    _CACHE_CTK_ICONES.clear()
    _CACHE_CTK_CINEMA.clear()
    _CACHE_CTK_CAL3D.clear()
    _CACHE_CTK_CAL_PREVIEW.clear()
    _CACHE_CTK_BOTAO.clear()
    _ULTIMO_ROOT_ID = None


def _desenhar_retangulo_degrade(
    w2: int,
    h2: int,
    r2: int,
    cor_ini: Tuple[int, int, int],
    cor_fim: Tuple[int, int, int],
    border_col: Tuple[int, int, int, int],
    alpha_base: int = 255,
    border_w: int = 2,
) -> Image.Image:
    """
    Gera retângulo arredondado RGBA em 2x com degradê diagonal suave,
    brilho especular superior sutil e cantos externos 100% transparentes.
    """
    gw, gh = 64, 32
    grad_small = Image.new("RGBA", (gw, gh))
    px = grad_small.load()
    for py in range(gh):
        vy = py / max(1, gh - 1)
        # Brilho especular suave nos 38% superiores
        sheen = max(0.0, 1.0 - (vy / 0.38)) * 34.0 if vy < 0.38 else 0.0
        for pxx in range(gw):
            vx = pxx / max(1, gw - 1)
            t = 0.65 * vx + 0.35 * vy
            r = int(cor_ini[0] + (cor_fim[0] - cor_ini[0]) * t + sheen)
            g = int(cor_ini[1] + (cor_fim[1] - cor_ini[1]) * t + sheen)
            b = int(cor_ini[2] + (cor_fim[2] - cor_ini[2]) * t + sheen)
            px[pxx, py] = (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)), alpha_base)

    grad = grad_small.resize((w2, h2), Image.Resampling.BILINEAR)
    mask = Image.new("L", (w2, h2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((1, 1, w2 - 2, h2 - 2), radius=r2, fill=alpha_base)
    grad.putalpha(mask)

    draw = ImageDraw.Draw(grad)
    draw.rounded_rectangle((1, 1, w2 - 2, h2 - 2), radius=r2, outline=border_col, width=border_w)
    return grad


def obter_fundo_degrade_inicio(
    largura: int,
    altura: int,
    modo: str = "dark",
) -> Image.Image:
    """
    Gera um fundo em degradê suave com glow radial ambiente (âmbar/laranja no topo
    e ciano/índigo na base em Dark Mode; gradiente claro suave em Light Mode).
    Renderizado em grid reduzido (160x90) e ampliado via BICUBIC para máxima fluidez.
    """
    largura = max(320, int(largura))
    altura = max(240, int(altura))
    modo_norm = "light" if str(modo).lower() == "light" else "dark"

    chave = (largura, altura, modo_norm)
    if chave in _CACHE_PIL_FUNDO:
        return _CACHE_PIL_FUNDO[chave]

    gw, gh = 160, 90
    base = Image.new("RGB", (gw, gh))
    pixels = base.load()

    if modo_norm == "dark":
        for py in range(gh):
            ny = py / (gh - 1)
            # Base vertical: navy profundo (#060b14) -> azul-petróleo noturno (#0c1728) -> (#070d19)
            mid_v = math.sin(ny * math.pi)
            br = 6.0 + 6.0 * mid_v
            bg = 11.0 + 12.0 * mid_v
            bb = 20.0 + 20.0 * mid_v

            for px in range(gw):
                nx = px / (gw - 1)
                # Glow 1: quente (laranja/âmbar) sutil atrás do Hero
                d1 = ((nx - 0.50) / 0.36) ** 2 + ((ny - 0.14) / 0.28) ** 2
                g1 = math.exp(-d1 * 1.45)

                # Glow 2: azul-petróleo / ciano atmosférico na região centro-esquerda
                d2 = ((nx - 0.22) / 0.42) ** 2 + ((ny - 0.68) / 0.38) ** 2
                g2 = math.exp(-d2 * 1.50)

                # Glow 3: petróleo-índigo sutil na região direita
                d3 = ((nx - 0.80) / 0.38) ** 2 + ((ny - 0.64) / 0.40) ** 2
                g3 = math.exp(-d3 * 1.55)

                r = min(255, int(br + 40.0 * g1 + 4.0 * g2 + 18.0 * g3))
                g = min(255, int(bg + 17.0 * g1 + 28.0 * g2 + 18.0 * g3))
                b = min(255, int(bb + 11.0 * g1 + 44.0 * g2 + 34.0 * g3))
                pixels[px, py] = (r, g, b)
    else:
        for py in range(gh):
            ny = py / (gh - 1)
            br = 248.0 - 12.0 * ny
            bg = 250.0 - 7.0 * ny
            bb = 253.0 - 1.0 * ny

            for px in range(gw):
                nx = px / (gw - 1)
                d1 = ((nx - 0.50) / 0.38) ** 2 + ((ny - 0.14) / 0.30) ** 2
                g1 = math.exp(-d1 * 1.5)

                d2 = ((nx - 0.22) / 0.40) ** 2 + ((ny - 0.74) / 0.36) ** 2
                g2 = math.exp(-d2 * 1.5)

                r = max(0, min(255, int(br + 7.0 * g1 - 12.0 * g2)))
                g = max(0, min(255, int(bg - 1.0 * g1 - 2.0 * g2)))
                b = max(0, min(255, int(bb - 6.0 * g1 + 3.0 * g2)))
                pixels[px, py] = (r, g, b)

    final = base.resize((largura, altura), Image.Resampling.BICUBIC)
    if len(_CACHE_PIL_FUNDO) >= 6:
        _CACHE_PIL_FUNDO.clear()
    _CACHE_PIL_FUNDO[chave] = final
    return final


def obter_pil_botao_hero(
    texto: str,
    largura: int,
    altura: int,
    primario: bool = True,
    hover: bool = False,
    modo: str = "dark",
    raio: int = 12,
) -> Image.Image:
    """Gera botão arredondado RGBA com degradê em 2x para posicionamento transparente em Canvas."""
    modo_norm = "light" if str(modo).lower() == "light" else "dark"
    chave = (texto, int(largura), int(altura), primario, hover, modo_norm, raio)
    if chave in _CACHE_PIL_BOTAO:
        return _CACHE_PIL_BOTAO[chave]

    w2, h2 = int(largura) * 2, int(altura) * 2
    r2 = min(int(raio) * 2, min(w2, h2) // 2 - 2)

    if primario:
        cor_ini = (255, 148, 97) if hover else (255, 126, 71)
        cor_fim = (240, 76, 41) if hover else (230, 62, 31)
        border_col = (255, 195, 165, 175) if hover else (255, 195, 165, 110)
        alpha_base = 255
        text_col = (255, 255, 255, 255)
    elif modo_norm == "dark":
        cor_ini = (56, 76, 118) if hover else (42, 58, 92)
        cor_fim = (25, 37, 62) if hover else (17, 25, 43)
        border_col = (255, 255, 255, 110) if hover else (255, 255, 255, 62)
        alpha_base = 235 if hover else 215
        text_col = (255, 255, 255, 255)
    else:
        cor_ini = (248, 250, 252) if hover else (255, 255, 255)
        cor_fim = (219, 229, 244) if hover else (232, 239, 249)
        border_col = (148, 163, 184, 230) if hover else (148, 163, 184, 195)
        alpha_base = 250 if hover else 242
        text_col = (15, 23, 42, 255)

    img = _desenhar_retangulo_degrade(w2, h2, r2, cor_ini, cor_fim, border_col, alpha_base=alpha_base, border_w=2)
    draw = ImageDraw.Draw(img)

    f_btn = _carregar_fonte_pil(max(20, int(h2 * 0.34)), bold=True)
    tb = draw.textbbox((0, 0), texto, font=f_btn)
    tw = tb[2] - tb[0]
    th = tb[3] - tb[1]
    tx = (w2 - tw) // 2 - tb[0]
    ty = (h2 - th) // 2 - tb[1]
    draw.text((tx, ty), texto, font=f_btn, fill=text_col)

    final = img.resize((int(largura), int(altura)), Image.Resampling.LANCZOS)
    _CACHE_PIL_BOTAO[chave] = final
    return final


def _carregar_fonte_pil(tamanho: int, bold: bool = False, titulo: bool = False) -> ImageFont.FreeTypeFont:
    """Carrega Plus Jakarta Sans (títulos) ou Inter (corpo/tags) de assets/fonts, com fallback Segoe UI."""
    pasta_fontes = Path(__file__).resolve().parents[1] / "assets" / "fonts"
    if titulo:
        candidatos = (
            [
                pasta_fontes / "PlusJakartaSans-Bold.ttf",
                pasta_fontes / "PlusJakartaSans-SemiBold.ttf",
                Path(r"C:\Windows\Fonts\segoeuib.ttf"),
            ]
            if bold
            else [
                pasta_fontes / "PlusJakartaSans-Medium.ttf",
                pasta_fontes / "PlusJakartaSans-Regular.ttf",
                Path(r"C:\Windows\Fonts\segoeui.ttf"),
            ]
        )
    else:
        candidatos = (
            [
                pasta_fontes / "Inter-Bold.ttf",
                pasta_fontes / "Inter-SemiBold.ttf",
                Path(r"C:\Windows\Fonts\segoeuib.ttf"),
            ]
            if bold
            else [
                pasta_fontes / "Inter-Regular.ttf",
                pasta_fontes / "Inter-Medium.ttf",
                Path(r"C:\Windows\Fonts\segoeui.ttf"),
            ]
        )
    for caminho in candidatos:
        if caminho.is_file():
            try:
                return ImageFont.truetype(str(caminho), size=tamanho)
            except Exception:
                pass
    return ImageFont.load_default()


def _quebrar_texto_pil(
    draw: ImageDraw.ImageDraw,
    texto: str,
    fonte_pil: ImageFont.FreeTypeFont,
    largura_max: int,
    max_linhas: int = 2,
) -> list:
    """Quebra texto em até `max_linhas` linhas respeitando a largura máxima em pixels."""
    palavras = str(texto or "").split()
    if not palavras:
        return []
    linhas = []
    atual = palavras[0]
    for palavra in palavras[1:]:
        teste = f"{atual} {palavra}"
        bbox = draw.textbbox((0, 0), teste, font=fonte_pil)
        if (bbox[2] - bbox[0]) <= largura_max:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
            if len(linhas) == max_linhas - 1:
                break
    restante_idx = sum(len(l.split()) for l in linhas)
    sobra = " ".join(palavras[restante_idx:])
    if sobra:
        bbox = draw.textbbox((0, 0), sobra, font=fonte_pil)
        while (bbox[2] - bbox[0]) > largura_max and len(sobra) > 4:
            sobra = sobra[:-2].rstrip() + "…"
            bbox = draw.textbbox((0, 0), sobra, font=fonte_pil)
        linhas.append(sobra)
    return linhas[:max_linhas]


def obter_pil_card_cinema_categoria(
    slug: str,
    titulo: str,
    descricao: str,
    tags: Tuple[str, ...],
    cor_tag_texto: str,
    cor_borda_hover: str,
    largura: int = CARD_CINEMA_LARGURA,
    altura: int = CARD_CINEMA_ALTURA,
    hover: bool = False,
) -> Image.Image:
    """
    Compõe e retorna a imagem PIL RGBA de um card full-bleed estilo Cinema / Apple TV:
    renderizada em 2x retina para máxima nitidez e reduzida via LANCZOS para `(largura, altura)`.
    """
    chave = (slug, titulo, descricao, tuple(tags), cor_tag_texto, cor_borda_hover, int(largura), int(altura), hover)
    if chave in _CACHE_PIL_CINEMA_FINAL:
        return _CACHE_PIL_CINEMA_FINAL[chave]

    largura = int(largura)
    altura = int(altura)
    w2, h2 = largura * 2, altura * 2

    raw = _CACHE_PIL_CINEMA_RAW.get(slug)
    if raw is None:
        caminho = Path(__file__).resolve().parents[1] / "assets" / "categories" / f"{slug}.png"
        if caminho.is_file():
            try:
                with Image.open(caminho) as opened:
                    raw = opened.convert("RGBA")
                _CACHE_PIL_CINEMA_RAW[slug] = raw
            except Exception:
                raw = None

    if raw is not None:
        img = raw.copy()
        target_ratio = w2 / h2
        img_ratio = img.width / img.height
        if img_ratio > target_ratio:
            new_w = int(img.height * target_ratio)
            left = (img.width - new_w) // 2
            img = img.crop((left, 0, left + new_w, img.height))
        else:
            new_h = int(img.width / target_ratio)
            top = (img.height - new_h) // 2
            img = img.crop((0, top, img.width, top + new_h))

        if hover:
            zoom = 1.045
            zw = int(img.width / zoom)
            zh = int(img.height / zoom)
            zx = (img.width - zw) // 2
            zy = (img.height - zh) // 2
            img = img.crop((zx, zy, zx + zw, zy + zh))

        img = img.resize((w2, h2), Image.Resampling.LANCZOS)
    else:
        img = _criar_imagem_placeholder(slug, w2, h2)

    # Gradiente escuro de base (baixo para cima) para alto contraste do texto sobre a foto
    scrim = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    scrim_draw = ImageDraw.Draw(scrim)
    inicio_grad = int(h2 * 0.22)
    for y in range(inicio_grad, h2):
        prog = (y - inicio_grad) / max(1, (h2 - inicio_grad))
        alpha = int(248 * (prog ** 1.05))
        scrim_draw.line([(0, y), (w2, y)], fill=(8, 12, 22, alpha))
    img = Image.alpha_composite(img, scrim)

    draw = ImageDraw.Draw(img)
    escala_h = max(0.78, min(1.45, h2 / 490.0))
    pad_x = max(28, int(20 * 2 * escala_h))
    pad_bottom = max(24, int(18 * 2 * escala_h))
    max_text_w = w2 - (pad_x * 2)

    f_titulo = _carregar_fonte_pil(max(30, int(22 * 2 * escala_h)), bold=True, titulo=True)
    f_desc = _carregar_fonte_pil(max(19, int(25 * escala_h)), bold=False, titulo=False)
    f_tag = _carregar_fonte_pil(max(17, int(21 * escala_h)), bold=True, titulo=False)

    # Layout bottom-up: chips refinados -> descrição -> título
    tag_h = max(38, int(25 * 2 * escala_h))
    tag_y2 = h2 - pad_bottom
    tag_y1 = tag_y2 - tag_h
    tag_x = pad_x
    tag_gap = max(12, int(8 * 2 * escala_h))
    rgb_tag = ImageColor.getrgb(cor_tag_texto)

    for tag in tags:
        tb = draw.textbbox((0, 0), tag, font=f_tag)
        tw = tb[2] - tb[0]
        th = tb[3] - tb[1]
        pill_w = tw + max(28, int(20 * 2 * escala_h))
        draw.rounded_rectangle(
            (tag_x, tag_y1, tag_x + pill_w, tag_y2),
            radius=tag_h // 2,
            fill=(10, 15, 28, 215),
            outline=(*rgb_tag, 95),
            width=2,
        )
        tx = tag_x + (pill_w - tw) // 2 - tb[0]
        ty = tag_y1 + (tag_h - th) // 2 - tb[1]
        draw.text((tx, ty), tag, font=f_tag, fill=(*rgb_tag, 255))
        tag_x += pill_w + tag_gap

    linhas_desc = _quebrar_texto_pil(draw, descricao, f_desc, max_text_w, max_linhas=2)
    line_step = max(24, int(16 * 2 * escala_h))
    desc_bottom = tag_y1 - max(16, int(11 * 2 * escala_h))
    for idx_l, linha in enumerate(reversed(linhas_desc)):
        ly = desc_bottom - (idx_l + 1) * line_step
        draw.text((pad_x, ly + 2), linha, font=f_desc, fill=(0, 0, 0, 185))
        draw.text((pad_x, ly), linha, font=f_desc, fill=(226, 232, 240, 252))

    tb_tit = draw.textbbox((0, 0), titulo, font=f_titulo)
    tit_h = tb_tit[3] - tb_tit[1]
    desc_top = desc_bottom - len(linhas_desc) * line_step
    tit_y = desc_top - tit_h - max(12, int(9 * 2 * escala_h)) - tb_tit[1]
    draw.text((pad_x, tit_y + 3), titulo, font=f_titulo, fill=(0, 0, 0, 210))
    draw.text((pad_x, tit_y), titulo, font=f_titulo, fill=(255, 255, 255, 255))

    # Máscara arredondada e borda glass/glow
    raio_2x = max(22, int(CARD_CINEMA_RAIO * 2 * escala_h))
    mascara = Image.new("L", (w2, h2), 0)
    ImageDraw.Draw(mascara).rounded_rectangle((0, 0, w2 - 1, h2 - 1), radius=raio_2x, fill=255)
    img.putalpha(mascara)

    border_draw = ImageDraw.Draw(img)
    if hover:
        rgb_hb = ImageColor.getrgb(cor_borda_hover)
        border_draw.rounded_rectangle(
            (1, 1, w2 - 2, h2 - 2),
            radius=raio_2x,
            outline=(*rgb_hb, 240),
            width=4,
        )
    else:
        border_draw.rounded_rectangle(
            (1, 1, w2 - 2, h2 - 2),
            radius=raio_2x,
            outline=(255, 255, 255, 48),
            width=2,
        )

    final_img = img.resize((largura, altura), Image.Resampling.LANCZOS)
    if len(_CACHE_PIL_CINEMA_FINAL) >= 36:
        _CACHE_PIL_CINEMA_FINAL.clear()
    _CACHE_PIL_CINEMA_FINAL[chave] = final_img
    return final_img


def obter_card_cinema_categoria(
    slug: str,
    titulo: str,
    descricao: str,
    tags: Tuple[str, ...],
    cor_tag_texto: str,
    cor_borda_hover: str,
    largura: int = CARD_CINEMA_LARGURA,
    altura: int = CARD_CINEMA_ALTURA,
    hover: bool = False,
) -> ctk.CTkImage:
    """Retorna um CTkImage do card Cinema / Apple TV reutilizando o compositor PIL."""
    global _ULTIMO_ROOT_ID
    root_atual_id = id(tk._default_root) if tk._default_root is not None else None
    if root_atual_id != _ULTIMO_ROOT_ID:
        _CACHE_CTK_IMAGENS.clear()
        _CACHE_CTK_ICONES.clear()
        _CACHE_CTK_CINEMA.clear()
        _ULTIMO_ROOT_ID = root_atual_id

    chave = (slug, titulo, descricao, tuple(tags), cor_tag_texto, cor_borda_hover, int(largura), int(altura), hover)
    if chave in _CACHE_CTK_CINEMA:
        return _CACHE_CTK_CINEMA[chave]

    img = obter_pil_card_cinema_categoria(
        slug=slug,
        titulo=titulo,
        descricao=descricao,
        tags=tags,
        cor_tag_texto=cor_tag_texto,
        cor_borda_hover=cor_borda_hover,
        largura=largura,
        altura=altura,
        hover=hover,
    )
    ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(int(largura), int(altura)))
    _CACHE_CTK_CINEMA[chave] = ctk_img
    return ctk_img


def obter_icone_categoria(
    nome_categoria: str,
    tamanho: int = TAMANHO_ICONE_CATEGORIA,
) -> Optional[ctk.CTkImage]:
    """
    Carrega o ícone minimalista (light/dark, 64x64px transparente) da categoria
    em assets/icons e retorna um CTkImage nítido no tamanho especificado.
    """
    global _ULTIMO_ROOT_ID
    root_atual_id = id(tk._default_root) if tk._default_root is not None else None
    if root_atual_id != _ULTIMO_ROOT_ID:
        _CACHE_CTK_IMAGENS.clear()
        _CACHE_CTK_ICONES.clear()
        _CACHE_CTK_CINEMA.clear()
        _ULTIMO_ROOT_ID = root_atual_id

    info = CATEGORIAS_INFO.get(nome_categoria)
    if info and info.get("icone"):
        slug = info["icone"]
    else:
        slug = str(nome_categoria or "").strip().lower()
    if not slug:
        return None
    chave = (slug, tamanho)
    if chave in _CACHE_CTK_ICONES:
        return _CACHE_CTK_ICONES[chave]

    par_pil = _CACHE_PIL_ICONES.get(slug)
    if par_pil is None:
        pasta_icones = Path(__file__).resolve().parents[1] / "assets" / "icons"
        caminho_light = pasta_icones / f"{slug}_light.png"
        caminho_dark = pasta_icones / f"{slug}_dark.png"
        if not (caminho_light.is_file() and caminho_dark.is_file()):
            return None
        try:
            with Image.open(caminho_light) as img_l:
                pil_light = img_l.convert("RGBA")
            with Image.open(caminho_dark) as img_d:
                pil_dark = img_d.convert("RGBA")
            par_pil = (pil_light, pil_dark)
            _CACHE_PIL_ICONES[slug] = par_pil
        except Exception:
            return None

    ctk_icone = ctk.CTkImage(
        light_image=par_pil[0],
        dark_image=par_pil[1],
        size=(tamanho, tamanho),
    )
    _CACHE_CTK_ICONES[chave] = ctk_icone
    return ctk_icone

def obter_caminho_imagem_local(local_id: str) -> Optional[Path]:
    """Localiza o arquivo de imagem do local em assets/images."""
    raiz = Path(__file__).resolve().parents[1]
    pasta_imagens = raiz / "assets" / "images"
    
    extensoes = [".jpg", ".png", ".jpeg"]
    for ext in extensoes:
        candidato = pasta_imagens / f"{local_id}{ext}"
        if candidato.is_file():
            return candidato
            
    # Mapeamentos alternativos de ID
    mapa_aliases = {
        "teatro-da-paz": "teatro-da-paz.jpg",
        "praca-republica": "praca-republica.jpg",
        "basilica-nazare": "basilica-nazare.jpg",
        "feliz-lusitania": "feliz-lusitania.jpg",
        "ver-o-peso": "ver-o-peso.jpg",
        "estacao-das-docas": "estacao-das-docas.jpg",
        "mangal": "mangal.jpg",
        "ilha-combu": "ilha-combu.jpg",
        "bistro-guajara-noturno": "bistro-guajara-noturno.jpg",
    }
    alias = mapa_aliases.get(local_id)
    if alias and (pasta_imagens / alias).is_file():
        return pasta_imagens / alias
        
    return None


def obter_imagem_processada(
    local_id: str,
    largura: int,
    altura: int,
    raio: int = 12,
    apenas_topo: bool = False,
    gradiente_base: bool = False,
    cinematico: bool = True,
) -> ctk.CTkImage:
    """
    Carrega, recorta no aspecto desejado, aplica tratamento cinematográfico sutil,
    arredonda cantos e retorna um CTkImage vinculado com segurança à janela Tk atual.
    """
    global _ULTIMO_ROOT_ID
    root_atual_id = id(tk._default_root) if tk._default_root is not None else None
    if root_atual_id != _ULTIMO_ROOT_ID:
        _CACHE_CTK_IMAGENS.clear()
        _ULTIMO_ROOT_ID = root_atual_id

    chave = (local_id, largura, altura, raio, apenas_topo, gradiente_base, cinematico)
    if chave in _CACHE_CTK_IMAGENS:
        return _CACHE_CTK_IMAGENS[chave]

    img = _CACHE_PIL_IMAGENS.get(chave)
    if img is None:
        caminho = obter_caminho_imagem_local(local_id)
        if caminho and caminho.is_file():
            try:
                with Image.open(caminho) as raw:
                    if raw.format == "JPEG":
                        raw.draft("RGB", (largura * 2, altura * 2))
                    img = raw.convert("RGBA")
                target_ratio = largura / altura
                img_ratio = img.width / img.height
                if img_ratio > target_ratio:
                    new_w = int(img.height * target_ratio)
                    left = (img.width - new_w) // 2
                    img = img.crop((left, 0, left + new_w, img.height))
                else:
                    new_h = int(img.width / target_ratio)
                    top = (img.height - new_h) // 2
                    img = img.crop((0, top, img.width, top + new_h))
                img = img.resize((largura, altura), Image.Resampling.LANCZOS)
                if cinematico:
                    rgb = img.convert("RGB")
                    rgb = ImageEnhance.Contrast(rgb).enhance(1.07)
                    rgb = ImageEnhance.Color(rgb).enhance(1.06)
                    img = rgb.convert("RGBA")
            except Exception:
                img = _criar_imagem_placeholder(local_id, largura, altura)
        else:
            img = _criar_imagem_placeholder(local_id, largura, altura)

        # Degradê suave na base para transição orgânica com o corpo escuro do card
        if gradiente_base:
            scrim = Image.new("RGBA", (largura, altura), (0, 0, 0, 0))
            scrim_draw = ImageDraw.Draw(scrim)
            inicio = int(altura * 0.55)
            for y in range(inicio, altura):
                prog = (y - inicio) / max(1, (altura - inicio))
                alpha = int(225 * (prog ** 1.3))
                scrim_draw.line([(0, y), (largura, y)], fill=(22, 27, 42, alpha))
            img = Image.alpha_composite(img, scrim)

        # Arredondamento suave de cantos com máscara alpha
        if raio > 0:
            mascara = Image.new("L", (largura, altura), 0)
            draw = ImageDraw.Draw(mascara)
            if apenas_topo:
                draw.rounded_rectangle((0, 0, largura, altura), radius=raio, corners=(True, True, False, False), fill=255)
            else:
                draw.rounded_rectangle((0, 0, largura, altura), radius=raio, fill=255)
            img.putalpha(mascara)

        _CACHE_PIL_IMAGENS[chave] = img

    ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(largura, altura))
    _CACHE_CTK_IMAGENS[chave] = ctk_img
    return ctk_img


def _criar_imagem_placeholder(local_id: str, largura: int, altura: int) -> Image.Image:
    """Gera um banner estilizado em gradiente sutil quando não há foto."""
    img = Image.new("RGBA", (largura, altura), (15, 40, 71, 255))
    draw = ImageDraw.Draw(img)
    
    for y in range(altura):
        fator = y / altura
        r = int(15 + fator * 10)
        g = int(40 + fator * 20)
        b = int(71 + fator * 40)
        draw.line([(0, y), (largura, y)], fill=(r, g, b, 255))
        
    return img


# ======================================================================
# Compositores Glassmorphism RGBA (Cantos 100% Transparentes sem "Sobras")
# ======================================================================
def _carregar_foto_local_crop_2x(local_id: str, w2: int, h2: int, zoom: float = 1.0) -> Image.Image:
    """Carrega a foto de assets/images, recorta no aspecto w2:h2, aplica grade cinematográfica e redimensiona."""
    caminho = obter_caminho_imagem_local(local_id)
    if caminho and caminho.is_file():
        try:
            with Image.open(caminho) as raw:
                if raw.format == "JPEG":
                    raw.draft("RGB", (w2, h2))
                img = raw.convert("RGBA")
            target_ratio = w2 / float(h2)
            img_ratio = img.width / float(img.height)
            if img_ratio > target_ratio:
                new_w = int(img.height * target_ratio)
                left = (img.width - new_w) // 2
                img = img.crop((left, 0, left + new_w, img.height))
            else:
                new_h = int(img.width / target_ratio)
                top = (img.height - new_h) // 2
                img = img.crop((0, top, img.width, top + new_h))
            if zoom > 1.001:
                zw = int(img.width / zoom)
                zh = int(img.height / zoom)
                zx = (img.width - zw) // 2
                zy = (img.height - zh) // 2
                img = img.crop((zx, zy, zx + zw, zy + zh))
            img = img.resize((w2, h2), Image.Resampling.LANCZOS)
            rgb = img.convert("RGB")
            rgb = ImageEnhance.Contrast(rgb).enhance(1.07)
            rgb = ImageEnhance.Color(rgb).enhance(1.06)
            return rgb.convert("RGBA")
        except Exception:
            pass
    return _criar_imagem_placeholder(local_id, w2, h2)


def obter_pil_painel_glass(
    largura: int,
    altura: int,
    raio: int = 16,
    hover: bool = False,
    modo: str = "dark",
    cor_borda_hover: str = "#ff5c38",
    tint_amber: bool = False,
) -> Image.Image:
    """
    Gera painel em efeito vidro fosco (Glassmorphism) RGBA em 2x retina,
    com reflexo especular superior sutil e cantos 100% transparentes.
    """
    largura = max(60, int(largura))
    altura = max(36, int(altura))
    modo_norm = "light" if str(modo).lower() == "light" else "dark"
    chave = (largura, altura, int(raio), bool(hover), modo_norm, str(cor_borda_hover), bool(tint_amber))
    if chave in _CACHE_PIL_GLASS:
        return _CACHE_PIL_GLASS[chave]

    w2, h2 = largura * 2, altura * 2
    r2 = min(int(raio) * 2, min(w2, h2) // 2 - 2)
    img = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    if modo_norm == "dark":
        if tint_amber:
            base_fill = (42, 31, 16, 185)
            border_col = (217, 119, 6, 175)
        else:
            base_fill = (24, 34, 56, 198) if hover else (19, 27, 45, 182)
            border_col = (*ImageColor.getrgb(cor_borda_hover), 235) if hover else (255, 255, 255, 48)
    else:
        if tint_amber:
            base_fill = (255, 251, 235, 232)
            border_col = (217, 119, 6, 170)
        else:
            base_fill = (255, 255, 255, 240) if hover else (255, 255, 255, 224)
            border_col = (*ImageColor.getrgb(cor_borda_hover), 230) if hover else (203, 213, 225, 215)

    draw.rounded_rectangle((1, 1, w2 - 2, h2 - 2), radius=r2, fill=base_fill)

    # Brilho especular suave no topo do vidro
    if modo_norm == "dark" and not tint_amber:
        sheen = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sheen)
        sheen_h = max(12, int(h2 * 0.24))
        for y in range(2, sheen_h):
            a = int(22 * (1.0 - (y / float(sheen_h))))
            sd.line([(r2 // 2, y), (w2 - r2 // 2, y)], fill=(255, 255, 255, a))
        mask = Image.new("L", (w2, h2), 0)
        ImageDraw.Draw(mask).rounded_rectangle((1, 1, w2 - 2, h2 - 2), radius=r2, fill=255)
        sheen.putalpha(Image.composite(sheen.split()[3], Image.new("L", (w2, h2), 0), mask))
        img = Image.alpha_composite(img, sheen)
        draw = ImageDraw.Draw(img)

    draw.rounded_rectangle(
        (1, 1, w2 - 2, h2 - 2),
        radius=r2,
        outline=border_col,
        width=4 if hover else 2,
    )

    final = img.resize((largura, altura), Image.Resampling.LANCZOS)
    if len(_CACHE_PIL_GLASS) >= 48:
        _CACHE_PIL_GLASS.clear()
    _CACHE_PIL_GLASS[chave] = final
    return final


def _desenhar_icone_mao_celular(w2: int, h2: int, cor: Tuple[int, int, int, int]) -> Image.Image:
    """
    Desenha ícone vetorial minimalista (supersampled 4x) de uma mão orgânica
    segurando um celular inteiro, com curvas Bézier suaves para uso como logo.
    """
    s = max(224, max(int(w2), int(h2)) * 2)
    canvas = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    def _pt(nx: float, ny: float) -> Tuple[float, float]:
        return nx * s, ny * s

    def _amostrar_bezier_quad(p0, p1, p2, passos: int = 20):
        pts = []
        for i in range(passos + 1):
            t = i / float(passos)
            u = 1.0 - t
            x = (u * u) * p0[0] + 2.0 * u * t * p1[0] + (t * t) * p2[0]
            y = (u * u) * p0[1] + 2.0 * u * t * p1[1] + (t * t) * p2[1]
            pts.append((x, y))
        return pts

    def _traco_suave(pts, width_px: int):
        r_cap = width_px / 2.0
        rounded_pts = [(int(round(x)), int(round(y))) for x, y in pts]
        for idx in range(len(rounded_pts) - 1):
            draw.line([rounded_pts[idx], rounded_pts[idx + 1]], fill=cor, width=width_px)
        for px, py in rounded_pts:
            draw.ellipse(
                (int(round(px - r_cap)), int(round(py - r_cap)), int(round(px + r_cap)), int(round(py + r_cap))),
                fill=cor,
            )

    sw = max(4, int(round(s * 0.052)))
    sw_detalhe = max(3, int(round(s * 0.032)))
    r_phone = max(6, int(round(s * 0.068)))

    # 1. Celular inteiro centralizado ligeiramente à direita para equilibrar com o polegar
    p1 = (int(round(0.35 * s)), int(round(0.11 * s)))
    p2 = (int(round(0.73 * s)), int(round(0.69 * s)))
    draw.rounded_rectangle((p1[0], p1[1], p2[0], p2[1]), radius=r_phone, outline=cor, width=sw)
    _traco_suave([_pt(0.49, 0.18), _pt(0.59, 0.18)], sw_detalhe)
    _traco_suave([_pt(0.48, 0.62), _pt(0.60, 0.62)], sw_detalhe)

    # 2. Polegar esquerdo apoiado na lateral do aparelho + palma e base arredondada da mão
    curva_mao = []
    curva_mao.extend(_amostrar_bezier_quad(_pt(0.35, 0.40), _pt(0.24, 0.46), _pt(0.21, 0.58), 18))
    curva_mao.extend(_amostrar_bezier_quad(_pt(0.21, 0.58), _pt(0.19, 0.74), _pt(0.32, 0.83), 18)[1:])
    curva_mao.extend(_amostrar_bezier_quad(_pt(0.32, 0.83), _pt(0.49, 0.90), _pt(0.67, 0.83), 20)[1:])
    curva_mao.extend(_amostrar_bezier_quad(_pt(0.67, 0.83), _pt(0.79, 0.77), _pt(0.79, 0.60), 18)[1:])
    _traco_suave(curva_mao, sw)

    # 3. Dedos curvados abraçando suavemente a borda direita do celular
    for fy_top, fy_mid, fy_bot in (
        (0.31, 0.35, 0.39),
        (0.42, 0.46, 0.50),
        (0.53, 0.57, 0.61),
    ):
        dedo = _amostrar_bezier_quad(_pt(0.73, fy_top), _pt(0.83, fy_mid), _pt(0.73, fy_bot), 14)
        _traco_suave(dedo, sw)

    return canvas.resize((int(w2), int(h2)), Image.Resampling.LANCZOS)


def obter_pil_botao_acao(
    texto: str,
    largura: int,
    altura: int,
    estilo: str = "primary",
    hover: bool = False,
    modo: str = "dark",
    raio: int = 10,
) -> Image.Image:
    """
    Gera botão RGBA em degradê supersampled em 2x para Canvas e CTkButtons.
    Estilos: 'primary', 'success', 'glass', 'danger', 'accent'.
    """
    largura = max(28, int(largura))
    altura = max(24, int(altura))
    modo_norm = "light" if str(modo).lower() == "light" else "dark"
    chave = (str(texto), largura, altura, str(estilo), bool(hover), modo_norm, int(raio))
    if chave in _CACHE_PIL_ACAO:
        return _CACHE_PIL_ACAO[chave]

    w2, h2 = largura * 2, altura * 2
    r2 = min(int(raio) * 2, min(w2, h2) // 2 - 2)
    alpha_base = 255

    if estilo == "primary":
        cor_ini = (255, 148, 97) if hover else (255, 126, 71)
        cor_fim = (240, 76, 41) if hover else (230, 62, 31)
        border_col = (255, 195, 165, 180) if hover else (255, 195, 165, 110)
        text_col = (255, 255, 255, 255)
    elif estilo == "success":
        cor_ini = (52, 211, 153) if hover else (16, 185, 129)
        cor_fim = (5, 150, 105) if hover else (4, 120, 87)
        border_col = (110, 231, 183, 185) if hover else (110, 231, 183, 120)
        text_col = (255, 255, 255, 255)
    elif estilo == "accent":
        cor_ini = (56, 189, 248) if hover else (14, 165, 233)
        cor_fim = (2, 132, 199) if hover else (3, 105, 161)
        border_col = (125, 211, 252, 185) if hover else (56, 189, 248, 120)
        text_col = (255, 255, 255, 255)
    elif estilo == "danger":
        if modo_norm == "dark":
            cor_ini = (220, 38, 38) if hover else (82, 24, 42)
            cor_fim = (153, 27, 27) if hover else (36, 14, 26)
            border_col = (248, 113, 113, 210) if hover else (248, 113, 113, 120)
            alpha_base = 245 if hover else 220
            text_col = (255, 255, 255, 255) if hover else (248, 113, 113, 255)
        else:
            cor_ini = (239, 68, 68) if hover else (254, 242, 242)
            cor_fim = (185, 28, 28) if hover else (254, 226, 226)
            border_col = (220, 38, 38, 220) if hover else (248, 113, 113, 180)
            alpha_base = 250 if hover else 242
            text_col = (255, 255, 255, 255) if hover else (220, 38, 38, 255)
    else:  # glass
        if modo_norm == "dark":
            cor_ini = (56, 76, 118) if hover else (42, 58, 92)
            cor_fim = (25, 37, 62) if hover else (17, 25, 43)
            border_col = (255, 255, 255, 110) if hover else (255, 255, 255, 62)
            alpha_base = 235 if hover else 215
            text_col = (255, 255, 255, 255)
        else:
            cor_ini = (248, 250, 252) if hover else (255, 255, 255)
            cor_fim = (219, 229, 244) if hover else (232, 239, 249)
            border_col = (148, 163, 184, 230) if hover else (148, 163, 184, 195)
            alpha_base = 250 if hover else 242
            text_col = (15, 23, 42, 255)

    img = _desenhar_retangulo_degrade(w2, h2, r2, cor_ini, cor_fim, border_col, alpha_base=alpha_base, border_w=2)
    draw = ImageDraw.Draw(img)

    if texto:
        if texto.strip() in ("__logo_belem__", "≋") and largura <= altura + 12:
            icone_logo = _desenhar_icone_mao_celular(w2, h2, text_col)
            img = Image.alpha_composite(img, icone_logo)
        elif texto.strip() in ("✕", "×", "✖") and largura <= altura + 12:
            cx, cy = w2 // 2, h2 // 2
            arm = max(6, int(min(w2, h2) * 0.19))
            sw = max(3, int(min(w2, h2) * 0.075))
            r_tip = sw // 2
            draw.line([(cx - arm, cy - arm), (cx + arm, cy + arm)], fill=text_col, width=sw)
            draw.line([(cx - arm, cy + arm), (cx + arm, cy - arm)], fill=text_col, width=sw)
            for ex, ey in (
                (cx - arm, cy - arm),
                (cx + arm, cy + arm),
                (cx - arm, cy + arm),
                (cx + arm, cy - arm),
            ):
                draw.ellipse((ex - r_tip, ey - r_tip, ex + r_tip, ey + r_tip), fill=text_col)
        else:
            font_sz = max(18, min(int(h2 * 0.42), int(h2 * 0.36)))
            f_btn = _carregar_fonte_pil(font_sz, bold=True, titulo=False)
            tb = draw.textbbox((0, 0), texto, font=f_btn)
            tw = tb[2] - tb[0]
            th = tb[3] - tb[1]
            if tw > w2 - 16:
                f_btn = _carregar_fonte_pil(max(16, int(font_sz * (w2 - 16) / max(1, tw))), bold=True, titulo=False)
                tb = draw.textbbox((0, 0), texto, font=f_btn)
                tw = tb[2] - tb[0]
                th = tb[3] - tb[1]
            tx = (w2 - tw) // 2 - tb[0]
            ty = (h2 - th) // 2 - tb[1]
            draw.text((tx, ty), texto, font=f_btn, fill=text_col)

    final = img.resize((largura, altura), Image.Resampling.LANCZOS)
    if len(_CACHE_PIL_ACAO) >= 96:
        _CACHE_PIL_ACAO.clear()
    _CACHE_PIL_ACAO[chave] = final
    return final


def obter_ctk_botao_degrade(
    texto: str,
    largura: int,
    altura: int,
    estilo: str = "primary",
    hover: bool = False,
    modo: str = "dark",
    raio: int = 10,
) -> ctk.CTkImage:
    """Encapsula obter_pil_botao_acao em CTkImage com limpeza segura ao trocar de janela."""
    global _ULTIMO_ROOT_ID
    root = getattr(ctk, "_default_root", None)
    root_id = id(root) if root is not None else None
    if root_id is not None and _ULTIMO_ROOT_ID is not None and _ULTIMO_ROOT_ID != root_id:
        _CACHE_CTK_IMAGENS.clear()
        _CACHE_CTK_ICONES.clear()
        _CACHE_CTK_CINEMA.clear()
        _CACHE_CTK_BOTAO.clear()
    if root_id is not None:
        _ULTIMO_ROOT_ID = root_id

    largura = max(28, int(largura))
    altura = max(24, int(altura))
    modo_norm = "light" if str(modo).lower() == "light" else "dark"
    chave = (str(texto), largura, altura, str(estilo), bool(hover), modo_norm, int(raio))
    if chave in _CACHE_CTK_BOTAO:
        return _CACHE_CTK_BOTAO[chave]

    pil_img = obter_pil_botao_acao(texto, largura, altura, estilo=estilo, hover=hover, modo=modo_norm, raio=raio)
    img_ctk = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(largura, altura))
    if len(_CACHE_CTK_BOTAO) >= 128:
        _CACHE_CTK_BOTAO.clear()
    _CACHE_CTK_BOTAO[chave] = img_ctk
    return img_ctk


def obter_pil_card_explorar(
    local_id: str,
    nome: str,
    categoria_txt: str,
    rating: float,
    preco_bairro: str,
    largura: int,
    altura: int,
    hover: bool = False,
    modo: str = "dark",
) -> Image.Image:
    """
    Compõe card Glassmorphism RGBA em 2x retina para a aba Explorar:
    foto cinematográfica no topo + corpo em vidro fosco + chip + título Plus Jakarta Sans + zero sobras nos cantos.
    """
    largura = max(240, int(largura))
    altura = max(280, int(altura))
    modo_norm = "light" if str(modo).lower() == "light" else "dark"
    chave = (local_id, nome, categoria_txt, float(rating), preco_bairro, largura, altura, bool(hover), modo_norm)
    if chave in _CACHE_PIL_EXPLORAR:
        return _CACHE_PIL_EXPLORAR[chave]

    w2, h2 = largura * 2, altura * 2
    img_h2 = int(h2 * 0.56)
    escala_h = max(0.85, min(1.35, h2 / 680.0))

    # 1. Base glass
    card = obter_pil_painel_glass(
        largura,
        altura,
        raio=16,
        hover=hover,
        modo=modo_norm,
        cor_borda_hover="#ff5c38",
    ).resize((w2, h2), Image.Resampling.LANCZOS)

    # 2. Foto cinematográfica no topo com degradê na transição
    foto = _carregar_foto_local_crop_2x(local_id, w2, img_h2, zoom=1.035 if hover else 1.0)
    scrim = Image.new("RGBA", (w2, img_h2), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    inicio = int(img_h2 * 0.52)
    base_rgb = (19, 27, 45) if modo_norm == "dark" else (248, 250, 252)
    for y in range(inicio, img_h2):
        prog = (y - inicio) / max(1, (img_h2 - inicio))
        alpha = int(215 * (prog ** 1.3))
        sd.line([(0, y), (w2, y)], fill=(*base_rgb, alpha))
    foto = Image.alpha_composite(foto, scrim)

    # Aplica foto na porção superior respeitando os cantos arredondados superiores
    foto_canvas = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    foto_canvas.paste(foto, (0, 0))
    mask = Image.new("L", (w2, h2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((2, 2, w2 - 3, h2 - 3), radius=30, fill=255)
    foto_canvas.putalpha(Image.composite(foto_canvas.split()[3], Image.new("L", (w2, h2), 0), mask))
    card = Image.alpha_composite(card, foto_canvas)

    # Reaplica borda glass/glow por cima da foto
    b_draw = ImageDraw.Draw(card)
    b_col = (255, 92, 56, 238) if hover else ((255, 255, 255, 52) if modo_norm == "dark" else (203, 213, 225, 220))
    b_draw.rounded_rectangle((1, 1, w2 - 2, h2 - 2), radius=32, outline=b_col, width=4 if hover else 2)

    draw = ImageDraw.Draw(card)
    pad_x = int(16 * 2 * escala_h)
    y_body = img_h2 + int(14 * 2 * escala_h)

    f_chip = _carregar_fonte_pil(max(18, int(10.5 * 2 * escala_h)), bold=True, titulo=False)
    f_rate = _carregar_fonte_pil(max(20, int(12 * 2 * escala_h)), bold=True, titulo=False)
    f_tit = _carregar_fonte_pil(max(26, int(16 * 2 * escala_h)), bold=True, titulo=True)
    f_sub = _carregar_fonte_pil(max(20, int(12 * 2 * escala_h)), bold=False, titulo=False)

    # Linha 1: chip categoria + estrela
    tb_c = draw.textbbox((0, 0), categoria_txt, font=f_chip)
    cw_chip = (tb_c[2] - tb_c[0]) + int(20 * 2 * escala_h)
    ch_chip = int(24 * 2 * escala_h)
    chip_bg = (14, 19, 33, 200) if modo_norm == "dark" else (241, 245, 249, 235)
    chip_bd = (56, 189, 248, 85) if modo_norm == "dark" else (191, 219, 254, 220)
    chip_fg = (56, 189, 248, 255) if modo_norm == "dark" else (3, 105, 161, 255)
    draw.rounded_rectangle((pad_x, y_body, pad_x + cw_chip, y_body + ch_chip), radius=ch_chip // 2, fill=chip_bg, outline=chip_bd, width=2)
    draw.text(
        (pad_x + (cw_chip - (tb_c[2] - tb_c[0])) // 2 - tb_c[0], y_body + (ch_chip - (tb_c[3] - tb_c[1])) // 2 - tb_c[1]),
        categoria_txt,
        font=f_chip,
        fill=chip_fg,
    )

    rate_txt = f"★ {rating:.1f}"
    tb_r = draw.textbbox((0, 0), rate_txt, font=f_rate)
    draw.text(
        (w2 - pad_x - (tb_r[2] - tb_r[0]) - tb_r[0], y_body + (ch_chip - (tb_r[3] - tb_r[1])) // 2 - tb_r[1]),
        rate_txt,
        font=f_rate,
        fill=(245, 158, 11, 255),
    )

    # Linha 2: Título Plus Jakarta Sans
    y_tit = y_body + ch_chip + int(10 * 2 * escala_h)
    tit_col = (255, 255, 255, 255) if modo_norm == "dark" else (15, 23, 42, 255)
    linhas_tit = _quebrar_texto_pil(draw, nome, f_tit, w2 - pad_x * 2, max_linhas=1)
    draw.text((pad_x, y_tit), linhas_tit[0] if linhas_tit else nome, font=f_tit, fill=tit_col)

    # Linha 3: Preço • Bairro
    y_sub = y_tit + int(24 * 2 * escala_h)
    sub_col = (203, 213, 225, 240) if modo_norm == "dark" else (71, 85, 105, 255)
    draw.text((pad_x, y_sub), preco_bairro, font=f_sub, fill=sub_col)

    final = card.resize((largura, altura), Image.Resampling.LANCZOS)
    if len(_CACHE_PIL_EXPLORAR) >= 48:
        _CACHE_PIL_EXPLORAR.clear()
    _CACHE_PIL_EXPLORAR[chave] = final
    return final


def obter_pil_card_parada_roteiro(
    local_id: str,
    nome: str,
    horario: str,
    local_duracao: str,
    descricao: str,
    largura: int,
    altura: int,
    hover: bool = False,
    modo: str = "dark",
) -> Image.Image:
    """
    Compõe card Glassmorphism RGBA em 2x retina para cada parada de Meu Roteiro:
    foto cinematográfica ampla à esquerda + vidro fosco + título + horário + descrição sem espaços mortos.
    """
    largura = max(460, int(largura))
    altura = max(136, int(altura))
    modo_norm = "light" if str(modo).lower() == "light" else "dark"
    chave = (local_id, nome, horario, local_duracao, descricao, largura, altura, bool(hover), modo_norm)
    if chave in _CACHE_PIL_PARADA:
        return _CACHE_PIL_PARADA[chave]

    w2, h2 = largura * 2, altura * 2
    escala_h = max(0.85, min(1.30, h2 / 304.0))

    card = obter_pil_painel_glass(
        largura,
        altura,
        raio=16,
        hover=hover,
        modo=modo_norm,
        cor_borda_hover="#ff5c38",
    ).resize((w2, h2), Image.Resampling.LANCZOS)

    pad = int(14 * 2 * escala_h)
    foto_h = h2 - pad * 2
    foto_w = int(foto_h * 1.58)
    foto = _carregar_foto_local_crop_2x(local_id, foto_w, foto_h, zoom=1.03 if hover else 1.0)

    scrim = Image.new("RGBA", (foto_w, foto_h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    inicio = int(foto_h * 0.58)
    for y in range(inicio, foto_h):
        prog = (y - inicio) / max(1, (foto_h - inicio))
        sd.line([(0, y), (foto_w, y)], fill=(14, 19, 33, int(190 * (prog ** 1.3))))
    foto = Image.alpha_composite(foto, scrim)

    f_mask = Image.new("L", (foto_w, foto_h), 0)
    ImageDraw.Draw(f_mask).rounded_rectangle((0, 0, foto_w - 1, foto_h - 1), radius=int(12 * 2 * escala_h), fill=255)
    foto.putalpha(f_mask)
    card.alpha_composite(foto, dest=(pad, pad))

    draw = ImageDraw.Draw(card)
    x_txt = pad + foto_w + int(16 * 2 * escala_h)
    # Reserva espaço no topo direito para os botões Ver Guia e X
    btn_area_w = int(136 * 2 * escala_h)
    max_top_w = w2 - x_txt - pad - btn_area_w
    max_body_w = w2 - x_txt - pad

    f_tit = _carregar_fonte_pil(max(26, int(16 * 2 * escala_h)), bold=True, titulo=True)
    f_hora = _carregar_fonte_pil(max(18, int(10 * 2 * escala_h)), bold=True, titulo=False)
    f_meta = _carregar_fonte_pil(max(20, int(12 * 2 * escala_h)), bold=False, titulo=False)
    f_desc = _carregar_fonte_pil(max(20, int(12 * 2 * escala_h)), bold=False, titulo=False)

    tit_col = (255, 255, 255, 255) if modo_norm == "dark" else (15, 23, 42, 255)
    meta_col = (180, 194, 214, 240) if modo_norm == "dark" else (71, 85, 105, 255)
    desc_col = (226, 232, 240, 245) if modo_norm == "dark" else (30, 41, 59, 255)

    # Pill de horário
    tb_h = draw.textbbox((0, 0), horario, font=f_hora)
    hw = (tb_h[2] - tb_h[0]) + int(18 * 2 * escala_h)
    hh = int(22 * 2 * escala_h)

    # Título truncado caso necessário para caber ao lado da pill de horário
    max_tit_w = max(120, max_top_w - hw - int(10 * 2 * escala_h))
    tit_line = _quebrar_texto_pil(draw, nome, f_tit, max_tit_w, max_linhas=1)
    tit_txt = tit_line[0] if tit_line else nome
    tb_t = draw.textbbox((0, 0), tit_txt, font=f_tit)

    y_top = pad + int(2 * 2 * escala_h)
    draw.text((x_txt, y_top), tit_txt, font=f_tit, fill=tit_col)

    hx = x_txt + (tb_t[2] - tb_t[0]) + int(10 * 2 * escala_h)
    hy = y_top + int(1 * 2 * escala_h)
    h_bg = (14, 19, 33, 200) if modo_norm == "dark" else (241, 245, 249, 235)
    h_bd = (56, 189, 248, 85) if modo_norm == "dark" else (191, 219, 254, 220)
    h_fg = (56, 189, 248, 255) if modo_norm == "dark" else (3, 105, 161, 255)
    draw.rounded_rectangle((hx, hy, hx + hw, hy + hh), radius=hh // 2, fill=h_bg, outline=h_bd, width=2)
    draw.text(
        (hx + (hw - (tb_h[2] - tb_h[0])) // 2 - tb_h[0], hy + (hh - (tb_h[3] - tb_h[1])) // 2 - tb_h[1]),
        horario,
        font=f_hora,
        fill=h_fg,
    )

    # Linha de Bairro e Duração
    y_meta = y_top + int(28 * 2 * escala_h)
    draw.text((x_txt, y_meta), local_duracao, font=f_meta, fill=meta_col)

    # Descrição em até 2 linhas
    y_desc = y_meta + int(24 * 2 * escala_h)
    linhas_d = _quebrar_texto_pil(draw, descricao, f_desc, max_body_w, max_linhas=2)
    for idx_d, ld in enumerate(linhas_d):
        draw.text((x_txt, y_desc + idx_d * int(17 * 2 * escala_h)), ld, font=f_desc, fill=desc_col)

    final = card.resize((largura, altura), Image.Resampling.LANCZOS)
    if len(_CACHE_PIL_PARADA) >= 32:
        _CACHE_PIL_PARADA.clear()
    _CACHE_PIL_PARADA[chave] = final
    return final


def _desenhar_icone_oculos_pil(tamanho: int) -> Image.Image:
    """Desenha um ícone vetorial limpo e nítido de óculos de sol com raios solares em RGBA."""
    s = max(64, int(tamanho) * 2)
    ic = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(ic)

    laranja = (255, 118, 52, 255)
    lente = (22, 16, 20, 245)
    reflexo = (255, 185, 130, 145)

    # Raios solares sutis no canto superior esquerdo (estilo referência visual)
    d.line([(int(s * 0.10), int(s * 0.30)), (int(s * 0.22), int(s * 0.38))], fill=laranja, width=max(4, s // 22))
    d.line([(int(s * 0.20), int(s * 0.14)), (int(s * 0.28), int(s * 0.28))], fill=laranja, width=max(4, s // 22))
    d.line([(int(s * 0.34), int(s * 0.10)), (int(s * 0.36), int(s * 0.24))], fill=laranja, width=max(4, s // 22))

    # Corpo dos óculos desenhado horizontal e depois rotacionado suavemente
    oc = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    od = ImageDraw.Draw(oc)
    top_y = int(s * 0.42)
    bot_y = int(s * 0.72)
    frame_r = max(8, s // 14)

    # Armação superior contínua + ponte nasal
    od.rounded_rectangle((int(s * 0.12), top_y, int(s * 0.47), bot_y), radius=frame_r, fill=laranja)
    od.rounded_rectangle((int(s * 0.53), top_y, int(s * 0.88), bot_y), radius=frame_r, fill=laranja)
    od.rectangle((int(s * 0.44), int(s * 0.44), int(s * 0.56), int(s * 0.52)), fill=laranja)
    od.rectangle((int(s * 0.10), top_y, int(s * 0.90), int(s * 0.48)), fill=laranja)

    # Lentes escuras com reflexo diagonal
    pad_l = max(4, s // 26)
    od.rounded_rectangle(
        (int(s * 0.15), top_y + pad_l, int(s * 0.44), bot_y - pad_l),
        radius=max(4, frame_r - 3),
        fill=lente,
    )
    od.rounded_rectangle(
        (int(s * 0.56), top_y + pad_l, int(s * 0.85), bot_y - pad_l),
        radius=max(4, frame_r - 3),
        fill=lente,
    )
    od.line([(int(s * 0.20), top_y + pad_l + 4), (int(s * 0.26), bot_y - pad_l - 4)], fill=reflexo, width=max(2, s // 40))
    od.line([(int(s * 0.61), top_y + pad_l + 4), (int(s * 0.67), bot_y - pad_l - 4)], fill=reflexo, width=max(2, s // 40))

    oc_rot = oc.rotate(12, resample=Image.Resampling.BICUBIC, center=(int(s * 0.52), int(s * 0.58)))
    ic.alpha_composite(oc_rot)
    return ic.resize((tamanho, tamanho), Image.Resampling.LANCZOS)


def _desenhar_icone_coco_pil(tamanho: int) -> Image.Image:
    """Desenha um ícone vetorial nítido de coco verde com canudo listrado e folha tropical em 2x."""
    s = max(64, int(tamanho) * 2)
    ic = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(ic)

    verde_esc = (42, 132, 38, 255)
    verde_vivo = (132, 204, 22, 255)
    verde_luz = (190, 242, 100, 210)
    casca_corte = (242, 224, 188, 255)
    agua = (102, 74, 48, 240)
    canudo_branco = (248, 250, 252, 255)
    canudo_verm = (239, 68, 68, 255)

    # Folha tropical sutil atrás
    d.polygon(
        [(int(s * 0.08), int(s * 0.72)), (int(s * 0.34), int(s * 0.50)), (int(s * 0.86), int(s * 0.82)), (int(s * 0.22), int(s * 0.88))],
        fill=verde_esc,
    )

    # Canudo vermelho e branco saindo do coco
    sx1, sy1 = int(s * 0.48), int(s * 0.44)
    sx2, sy2 = int(s * 0.74), int(s * 0.14)
    w_can = max(6, int(s * 0.075))
    d.line([(sx1, sy1), (sx2, sy2)], fill=canudo_branco, width=w_can)
    for k in range(3):
        t0 = 0.20 + k * 0.26
        t1 = min(0.95, t0 + 0.12)
        px0, py0 = int(sx1 + (sx2 - sx1) * t0), int(sy1 + (sy2 - sy1) * t0)
        px1, py1 = int(sx1 + (sx2 - sx1) * t1), int(sy1 + (sy2 - sy1) * t1)
        d.line([(px0, py0), (px1, py1)], fill=canudo_verm, width=w_can)

    # Corpo arredondado do coco verde
    cx1, cy1, cx2, cy2 = int(s * 0.16), int(s * 0.36), int(s * 0.78), int(s * 0.88)
    d.ellipse((cx1, cy1, cx2, cy2), fill=verde_vivo, outline=(255, 255, 255, 70), width=max(2, s // 55))
    # Brilho lateral
    d.arc((cx1 + int(s * 0.05), cy1 + int(s * 0.08), cx2 - int(s * 0.12), cy2 - int(s * 0.08)), start=130, end=210, fill=verde_luz, width=max(3, s // 34))

    # Topo cortado do coco e abertura
    d.ellipse((int(s * 0.24), int(s * 0.34), int(s * 0.70), int(s * 0.50)), fill=casca_corte)
    d.ellipse((int(s * 0.35), int(s * 0.37), int(s * 0.59), int(s * 0.46)), fill=agua)

    # Re-desenha o trecho inferior do canudo emergindo da abertura
    d.line([(sx1, int(s * 0.42)), (int(sx1 + (sx2 - sx1) * 0.28), int(sy1 + (sy2 - sy1) * 0.28))], fill=canudo_branco, width=w_can)
    return ic.resize((tamanho, tamanho), Image.Resampling.LANCZOS)


def _carregar_fundo_featured_2x(nome_arquivo: str, w2: int, h2: int, zoom: float = 1.0) -> Image.Image:
    """Carrega asset recortado de assets/featured/ mantendo proporção exata em 2x."""
    caminho = Path(__file__).resolve().parents[1] / "assets" / "featured" / nome_arquivo
    if caminho.is_file():
        try:
            with Image.open(caminho) as im:
                rgb = im.convert("RGB")
                iw, ih = rgb.size
                target_ratio = w2 / max(1, h2)
                src_ratio = iw / max(1, ih)
                if src_ratio > target_ratio:
                    crop_h = ih
                    crop_w = int(ih * target_ratio)
                else:
                    crop_w = iw
                    crop_h = int(iw / target_ratio)
                if zoom > 1.0:
                    crop_w = max(20, int(crop_w / zoom))
                    crop_h = max(20, int(crop_h / zoom))
                cx, cy = iw // 2, ih // 2
                x1 = max(0, cx - crop_w // 2)
                y1 = max(0, cy - crop_h // 2)
                rgb = rgb.crop((x1, y1, min(iw, x1 + crop_w), min(ih, y1 + crop_h)))
                return rgb.resize((w2, h2), Image.Resampling.LANCZOS).convert("RGBA")
        except Exception:
            pass
    return Image.new("RGBA", (w2, h2), (19, 27, 45, 255))


def obter_pil_card_destaque_home(
    tipo: str,
    eyebrow: str,
    titulo: str,
    subtitulo: str,
    largura: int,
    altura: int,
    hover: bool = False,
    modo: str = "dark",
    raio: int = 16,
) -> Image.Image:
    """
    Compõe os 2 cards de destaque lado a lado em 2x retina RGBA (cantos 100% transparentes):
    - 'alta': pôr do sol Ver-o-Peso (referência) + ícone vetorial de óculos de sol + seta laranja.
    - 'calendario': água de coco tropical (referência) + overlay escuro p/ contraste perfeito do texto.
    """
    largura = max(280, int(largura))
    altura = max(140, int(altura))
    modo_norm = "light" if str(modo).lower() == "light" else "dark"
    chave = (str(tipo), str(eyebrow), str(titulo), str(subtitulo), largura, altura, bool(hover), modo_norm, int(raio))
    if chave in _CACHE_PIL_DESTAQUE_HOME:
        return _CACHE_PIL_DESTAQUE_HOME[chave]

    w2, h2 = largura * 2, altura * 2
    r2 = min(int(raio) * 2, min(w2, h2) // 2 - 2)
    escala_h = max(0.75, min(1.35, min(w2 / 900.0, h2 / 560.0)))

    if tipo == "alta":
        base = _carregar_fundo_featured_2x("card_alta_sunset.png", w2, h2, zoom=1.035 if hover else 1.0)
        # Gradiente radial suave apenas na esquina superior esquerda (sem borda vertical visível)
        scrim = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
        sd = ImageDraw.Draw(scrim)
        topo_h = int(h2 * 0.48)
        limite_x = int(w2 * 0.68)
        for y in range(topo_h):
            py_prog = 1.0 - (y / max(1, topo_h))
            for x in range(0, limite_x, 4):
                px_prog = 1.0 - (x / max(1, limite_x))
                a = int(95 * (py_prog ** 1.1) * (px_prog ** 0.9))
                if a > 0:
                    sd.line([(x, y), (x + 3, y)], fill=(12, 9, 16, a))
        base = Image.alpha_composite(base, scrim)
    else:
        base = _carregar_fundo_featured_2x("card_coco_temporadas.png", w2, h2, zoom=1.035 if hover else 1.0)
        scrim = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
        sd = ImageDraw.Draw(scrim)
        inicio_x = int(w2 * 0.44)
        for x in range(inicio_x, w2):
            prog = (x - inicio_x) / max(1, (w2 - inicio_x))
            sd.line([(x, 0), (x, h2)], fill=(7, 32, 18, int(135 * (prog ** 0.9))))
        base = Image.alpha_composite(base, scrim)

    # Aplica cantos arredondados reais (alpha=0 fora)
    mask = Image.new("L", (w2, h2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((1, 1, w2 - 2, h2 - 2), radius=r2, fill=255)
    base.putalpha(mask)

    draw = ImageDraw.Draw(base)
    f_eye = _carregar_fonte_pil(max(18, int(11 * 2 * escala_h)), bold=True, titulo=False)
    f_tit = _carregar_fonte_pil(max(28, int(20 * 2 * escala_h)), bold=True, titulo=True)
    f_sub = _carregar_fonte_pil(max(18, int(12.5 * 2 * escala_h)), bold=False, titulo=False)

    pad_x = int(22 * 2 * escala_h)
    pad_y = int(18 * 2 * escala_h)

    if tipo == "alta":
        # Texto no topo esquerdo sobre a área escura (chapéu e óculos reais já vêm na arte)
        max_tw = int(w2 * 0.56)
        draw.text((pad_x, pad_y), eyebrow.upper(), font=f_eye, fill=(255, 134, 72, 255))
        linhas_t = _quebrar_texto_pil(draw, titulo, f_tit, max_tw, max_linhas=2)
        y_t = pad_y + int(22 * 2 * escala_h)
        step_t = int(25 * 2 * escala_h)
        for idx_l, linha in enumerate(linhas_t):
            draw.text((pad_x, y_t + idx_l * step_t), linha, font=f_tit, fill=(255, 255, 255, 255))
        y_sub = y_t + max(1, len(linhas_t)) * step_t + int(6 * 2 * escala_h)
        draw.text((pad_x, y_sub), subtitulo, font=f_sub, fill=(226, 232, 240, 245))

        # Botão circular de seta laranja no canto inferior direito
        btn_d = int(38 * 2 * escala_h)
        bx2 = w2 - pad_x
        by2 = h2 - int(14 * 2 * escala_h)
        bx1 = bx2 - btn_d
        by1 = by2 - btn_d
        circ_bg = (255, 118, 58, 255) if hover else (249, 115, 22, 255)
        draw.ellipse((bx1, by1, bx2, by2), fill=circ_bg, outline=(255, 210, 180, 190 if hover else 110), width=2)
        cx_a, cy_a = (bx1 + bx2) // 2, (by1 + by2) // 2
        arm = int(btn_d * 0.23)
        lw_a = max(4, int(btn_d * 0.08))
        draw.line([(cx_a - arm, cy_a), (cx_a + arm, cy_a)], fill=(255, 255, 255, 255), width=lw_a)
        draw.line([(cx_a + arm - int(arm * 0.65), cy_a - int(arm * 0.65)), (cx_a + arm, cy_a)], fill=(255, 255, 255, 255), width=lw_a)
        draw.line([(cx_a + arm - int(arm * 0.65), cy_a + int(arm * 0.65)), (cx_a + arm, cy_a)], fill=(255, 255, 255, 255), width=lw_a)

        border_col = (251, 146, 60, 250) if hover else (249, 115, 22, 215)
    else:
        # Card "Água de Coco": texto nítido deslocado à direita para não tocar na ponta do canudo
        x_txt = int(w2 * 0.52)
        max_tw = w2 - x_txt - pad_x
        y_coco_eye = int(h2 * 0.14)
        draw.text((x_txt, y_coco_eye), eyebrow.upper(), font=f_eye, fill=(190, 242, 100, 255))
        linhas_t = _quebrar_texto_pil(draw, titulo, f_tit, max_tw, max_linhas=2)
        y_t = int(h2 * 0.44)
        step_t = int(25 * 2 * escala_h)
        for idx_l, linha in enumerate(linhas_t):
            draw.text((x_txt, y_t + idx_l * step_t), linha, font=f_tit, fill=(255, 255, 255, 255))
        y_sub = y_t + max(1, len(linhas_t)) * step_t + int(8 * 2 * escala_h)
        linhas_s = _quebrar_texto_pil(draw, subtitulo, f_sub, max_tw, max_linhas=2)
        for idx_s, ls in enumerate(linhas_s):
            draw.text((x_txt, y_sub + idx_s * int(17 * 2 * escala_h)), ls, font=f_sub, fill=(226, 232, 240, 245))

        border_col = (190, 242, 100, 245) if hover else (132, 204, 22, 205)

    draw.rounded_rectangle((1, 1, w2 - 2, h2 - 2), radius=r2, outline=border_col, width=4 if hover else 3)

    final = base.resize((largura, altura), Image.Resampling.LANCZOS)
    if len(_CACHE_PIL_DESTAQUE_HOME) >= 24:
        _CACHE_PIL_DESTAQUE_HOME.clear()
    _CACHE_PIL_DESTAQUE_HOME[chave] = final
    return final


def obter_pil_icone_calendario_3d(
    nome_arquivo: str,
    largura: int,
    altura: Optional[int] = None,
) -> Optional[Image.Image]:
    """
    Carrega uma escultura 3D PNG transparente de assets/calendar_3d/ em memória
    e retorna um Image RGBA redimensionado com LANCZOS preservando a transparência.
    """
    largura = max(24, int(largura))
    altura = max(24, int(altura if altura is not None else largura))

    pil_raw = _CACHE_PIL_CAL3D.get(nome_arquivo)
    if pil_raw is None:
        caminho = Path(__file__).resolve().parents[1] / "assets" / "calendar_3d" / nome_arquivo
        if not caminho.is_file():
            return None
        try:
            with Image.open(caminho) as im:
                pil_raw = im.convert("RGBA")
            _CACHE_PIL_CAL3D[nome_arquivo] = pil_raw
        except Exception:
            return None

    return pil_raw.resize((largura, altura), Image.Resampling.LANCZOS)


def obter_icone_calendario_3d(
    nome_arquivo: str,
    largura: int,
    altura: Optional[int] = None,
) -> Optional[ctk.CTkImage]:
    """
    Carrega uma escultura 3D PNG transparente de assets/calendar_3d/ em memória
    e retorna um CTkImage LANCZOS preservando a transparência RGBA original.
    """
    global _ULTIMO_ROOT_ID
    root = getattr(ctk, "_default_root", None)
    root_id = id(root) if root is not None else None
    if root_id is not None and _ULTIMO_ROOT_ID is not None and _ULTIMO_ROOT_ID != root_id:
        _CACHE_CTK_IMAGENS.clear()
        _CACHE_CTK_ICONES.clear()
        _CACHE_CTK_CINEMA.clear()
        _CACHE_CTK_CAL3D.clear()
        _CACHE_CTK_BOTAO.clear()
    if root_id is not None:
        _ULTIMO_ROOT_ID = root_id

    largura = max(24, int(largura))
    altura = max(24, int(altura if altura is not None else largura))
    chave = (str(nome_arquivo), largura, altura)
    if chave in _CACHE_CTK_CAL3D:
        return _CACHE_CTK_CAL3D[chave]

    pil_rs = obter_pil_icone_calendario_3d(nome_arquivo, largura, altura)
    if pil_rs is None:
        return None
    ctk_img = ctk.CTkImage(light_image=pil_rs, dark_image=pil_rs, size=(largura, altura))
    _CACHE_CTK_CAL3D[chave] = ctk_img
    return ctk_img


def obter_pil_preview_proximo_mes(
    mes_num: int,
    nome_mes: str,
    texto: str,
    largura: int,
    altura: int,
    modo: str = "dark",
    hint_txt: str = "",
) -> Image.Image:
    """
    Gera a imagem PIL RGBA parcial do card do próximo mês com GaussianBlur via Pillow,
    fade alfa suave à direita e badge nítida 'A seguir' por cima, com cache em memória.
    """
    largura = max(180, int(largura))
    altura = max(220, int(altura))
    modo_norm = "light" if str(modo).lower() == "light" else "dark"
    chave = (int(mes_num), str(nome_mes), str(texto), largura, altura, modo_norm, str(hint_txt))
    if chave in _CACHE_PIL_CAL_PREVIEW:
        return _CACHE_PIL_CAL_PREVIEW[chave]

    # Monta um card virtual mais largo (1.78x) e recorta a metade esquerda para efeito "cartão cortado"
    w2, h2 = largura * 2, altura * 2
    full_w2 = int(w2 * 1.78)
    card_bg = obter_pil_painel_glass(full_w2 // 2, h2 // 2, raio=18, hover=False, modo=modo_norm).resize(
        (full_w2, h2), Image.Resampling.LANCZOS
    )

    draw = ImageDraw.Draw(card_bg)
    pad = 44
    pill_w, pill_h = 260, 56
    pill_img = _desenhar_retangulo_degrade(
        pill_w, pill_h, 28, (255, 126, 71), (230, 62, 31), (255, 195, 165, 110), alpha_base=245, border_w=2
    )
    card_bg.alpha_composite(pill_img, dest=(pad, pad))
    draw = ImageDraw.Draw(card_bg)

    f_pill = _carregar_fonte_pil(26, bold=True, titulo=True)
    m_up = nome_mes.upper()
    tb_p = draw.textbbox((0, 0), m_up, font=f_pill)
    draw.text(
        (pad + (pill_w - (tb_p[2] - tb_p[0])) // 2 - tb_p[0], pad + (pill_h - (tb_p[3] - tb_p[1])) // 2 - tb_p[1]),
        m_up,
        font=f_pill,
        fill=(255, 255, 255, 255),
    )

    draw.rounded_rectangle((pad, pad + 88, pad + 6, h2 - pad - 20), radius=3, fill=(255, 92, 56, 220))
    f_txt = _carregar_fonte_pil(26, bold=False, titulo=False)
    txt_col = (210, 220, 236, 220) if modo_norm == "dark" else (51, 65, 85, 220)
    linhas = _quebrar_texto_pil(draw, texto, f_txt, int(full_w2 * 0.44), max_linhas=5)
    for i, ln in enumerate(linhas):
        draw.text((pad + 24, pad + 92 + i * 38), ln, font=f_txt, fill=txt_col)

    ico_path = Path(__file__).resolve().parents[1] / "assets" / "calendar_3d" / f"mes_{int(mes_num):02d}.png"
    if ico_path.is_file():
        try:
            with Image.open(ico_path) as im_ico:
                ico_rgba = im_ico.convert("RGBA").resize((240, 240), Image.Resampling.LANCZOS)
                card_bg.alpha_composite(ico_rgba, dest=(w2 - 195, h2 - 260))
        except Exception:
            pass

    slice_img = card_bg.crop((0, 0, w2, h2))
    blurred = slice_img.filter(ImageFilter.GaussianBlur(radius=4.2))
    blurred = ImageEnhance.Contrast(blurred).enhance(0.82)
    blurred = ImageEnhance.Brightness(blurred).enhance(0.76 if modo_norm == "dark" else 0.94)

    r2 = 36
    mask = Image.new("L", (w2, h2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((1, 1, w2 - 2, h2 - 2), radius=r2, fill=255)
    mpx = mask.load()
    fade_start = int(w2 * 0.62)
    for x in range(fade_start, w2):
        ratio = max(0.0, 1.0 - ((x - fade_start) / max(1, (w2 - 4 - fade_start))) ** 1.35)
        for y in range(h2):
            mpx[x, y] = int(mpx[x, y] * ratio)
    blurred.putalpha(mask)

    if hint_txt:
        hd = ImageDraw.Draw(blurred)
        f_hint = _carregar_fonte_pil(24, bold=True, titulo=False)
        tbh = hd.textbbox((0, 0), hint_txt, font=f_hint)
        hw = (tbh[2] - tbh[0]) + 40
        hh = 48
        hx = max(16, (w2 - hw) // 2 - 10)
        hy = h2 - hh - 26
        h_bg = (15, 23, 42, 228) if modo_norm == "dark" else (255, 255, 255, 238)
        h_bd = (255, 92, 56, 200)
        h_fg = (255, 255, 255, 255) if modo_norm == "dark" else (15, 23, 42, 255)
        hd.rounded_rectangle((hx, hy, hx + hw, hy + hh), radius=24, fill=h_bg, outline=h_bd, width=2)
        hd.text(
            (hx + (hw - (tbh[2] - tbh[0])) // 2 - tbh[0], hy + (hh - (tbh[3] - tbh[1])) // 2 - tbh[1]),
            hint_txt,
            font=f_hint,
            fill=h_fg,
        )

    final_pil = blurred.resize((largura, altura), Image.Resampling.LANCZOS)
    if len(_CACHE_PIL_CAL_PREVIEW) >= 24:
        _CACHE_PIL_CAL_PREVIEW.clear()
    _CACHE_PIL_CAL_PREVIEW[chave] = final_pil
    return final_pil


def obter_ctk_preview_proximo_mes(
    mes_num: int,
    nome_mes: str,
    texto: str,
    largura: int,
    altura: int,
    modo: str = "dark",
    hint_txt: str = "",
) -> ctk.CTkImage:
    """
    Encapsula obter_pil_preview_proximo_mes em CTkImage com cache seguro para janelas Tk.
    """
    global _ULTIMO_ROOT_ID
    root = getattr(ctk, "_default_root", None)
    root_id = id(root) if root is not None else None
    if root_id is not None and _ULTIMO_ROOT_ID is not None and _ULTIMO_ROOT_ID != root_id:
        _CACHE_CTK_IMAGENS.clear()
        _CACHE_CTK_ICONES.clear()
        _CACHE_CTK_CINEMA.clear()
        _CACHE_CTK_CAL3D.clear()
        _CACHE_CTK_CAL_PREVIEW.clear()
        _CACHE_CTK_BOTAO.clear()
    if root_id is not None:
        _ULTIMO_ROOT_ID = root_id

    largura = max(180, int(largura))
    altura = max(220, int(altura))
    modo_norm = "light" if str(modo).lower() == "light" else "dark"
    chave = (int(mes_num), str(nome_mes), str(texto), largura, altura, modo_norm, str(hint_txt))
    if chave in _CACHE_CTK_CAL_PREVIEW:
        return _CACHE_CTK_CAL_PREVIEW[chave]

    final_pil = obter_pil_preview_proximo_mes(
        mes_num,
        nome_mes,
        texto,
        largura,
        altura,
        modo=modo_norm,
        hint_txt=hint_txt,
    )
    ctk_img = ctk.CTkImage(light_image=final_pil, dark_image=final_pil, size=(largura, altura))
    if len(_CACHE_CTK_CAL_PREVIEW) >= 24:
        _CACHE_CTK_CAL_PREVIEW.clear()
    _CACHE_CTK_CAL_PREVIEW[chave] = ctk_img
    return ctk_img


def obter_avatar_guia_3d(tamanho: int = 38) -> ctk.CTkImage:
    """
    Retorna o avatar circular 3D do Guia BelémNaMão em cache (usa assets/guia_avatar_3d.png
    se existir, ou compõe com o chapéu 3D regional de assets/calendar_3d/mes_05.png).
    """
    tamanho = max(24, int(tamanho))
    chave = ("__guia_avatar_3d__", tamanho, tamanho)
    if chave in _CACHE_CTK_CAL3D:
        return _CACHE_CTK_CAL3D[chave]

    s2 = tamanho * 2
    base = Image.new("RGBA", (s2, s2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(base)
    draw.ellipse((2, 2, s2 - 3, s2 - 3), fill=(19, 27, 45, 255), outline=(255, 92, 56, 255), width=4)

    assets_dir = Path(__file__).resolve().parents[1] / "assets"
    candidatos = [assets_dir / "guia_avatar_3d.png", assets_dir / "calendar_3d" / "mes_05.png"]
    for cand in candidatos:
        if cand.is_file():
            try:
                with Image.open(cand) as im:
                    ico = im.convert("RGBA")
                pad = int(s2 * 0.14)
                ico_rs = ico.resize((s2 - pad * 2, s2 - pad * 2), Image.Resampling.LANCZOS)
                mask = Image.new("L", (s2, s2), 0)
                ImageDraw.Draw(mask).ellipse((4, 4, s2 - 5, s2 - 5), fill=255)
                layer = Image.new("RGBA", (s2, s2), (0, 0, 0, 0))
                layer.paste(ico_rs, (pad, pad), ico_rs)
                layer.putalpha(Image.composite(layer.split()[3], Image.new("L", (s2, s2), 0), mask))
                base = Image.alpha_composite(base, layer)
                break
            except Exception:
                pass

    final_pil = base.resize((tamanho, tamanho), Image.Resampling.LANCZOS)
    ctk_img = ctk.CTkImage(light_image=final_pil, dark_image=final_pil, size=(tamanho, tamanho))
    _CACHE_CTK_CAL3D[chave] = ctk_img
    return ctk_img
