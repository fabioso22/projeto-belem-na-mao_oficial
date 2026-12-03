"""
Visual Principal do BelémNaMão — Guia Inteligente
Design Moderno, Clean, Profissional e Atrativo baseado no Design System oficial.
Suporte completo a i18n (PT-BR, EN, ES), Modo Claro/Escuro, Ranking Dinâmico e MySQL.
"""
from datetime import datetime
import json
from pathlib import Path
import time
import tkinter as tk
import tkinter.font as tkfont
import webbrowser
from typing import Any, Dict, List, Optional

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageTk

from services.catalogo import buscar_locais, carregar_locais, rotulo_preco
from services.assistente_guia import responder_pergunta_guia
from services.database import obter_top3_por_categoria_db
from services.recomendacao_sazonal import obter_recomendacao_mes
from services.i18n import (
    IDIOMAS_DISPONIVEIS,
    ROTULOS_IDIOMA,
    chave_preco_por_rotulo,
    get_idioma,
    lista_meses,
    set_idioma,
    t,
    traduzir_categoria,
    traduzir_categoria_desc,
    traduzir_local,
    traduzir_mes,
    traduzir_preco_filtro,
)
from services.roteiro import adicionar, carregar_roteiro, limpar, remover, salvar_roteiro
from views.theme import (
    ACCENT_CYAN,
    ACCENT_ORANGE,
    ACCENT_ORANGE_HOVER,
    ACCENT_ORANGE_SOFT,
    AMBER,
    BG,
    BTN_SECONDARY_BG,
    BTN_SECONDARY_BORDER,
    BTN_SECONDARY_HOVER,
    BTN_SECONDARY_TEXT,
    CARD_CINEMA_ALTURA,
    CARD_CINEMA_LARGURA,
    CARD_GLASS,
    CARD_GLASS_HOVER,
    CATEGORIAS_INFO,
    ERROR,
    FONT_CORPO,
    FONT_FAMILY,
    FONT_TITULO,
    HOME_CATEGORIAS_CARDS,
    LINE,
    LINE_LIGHT,
    NAV_BG,
    PANEL,
    PANEL_SUBTLE,
    PRIMARY,
    PRIMARY_BTN,
    PRIMARY_CONTAINER,
    PRIMARY_HOVER,
    PRIMARY_SOFT,
    SECONDARY,
    SECONDARY_FIXED,
    SECONDARY_HOVER,
    SEG_SELECTED_BG,
    SUCCESS,
    TAG_BG,
    TAG_BORDER,
    TAG_DARK_BG,
    TAG_TEXT,
    TAMANHO_ICONE_CATEGORIA,
    TERTIARY,
    TERTIARY_CONTAINER,
    TERTIARY_FIXED,
    ON_TERTIARY_FIXED,
    TEXT,
    TEXT_BRAND,
    TEXT_EXPLORAR,
    TEXT_KPI,
    TEXT_LIGHT,
    TEXT_MUTED,
    TEXT_TITLE,
    _carregar_foto_local_crop_2x,
    aplicar_icone_janela,
    fonte,
    fonte_titulo,
    obter_avatar_guia_3d,
    obter_card_cinema_categoria,
    obter_ctk_botao_degrade,
    obter_ctk_preview_proximo_mes,
    obter_fundo_degrade_inicio,
    obter_icone_calendario_3d,
    obter_icone_categoria,
    obter_imagem_processada,
    obter_pil_botao_acao,
    obter_pil_botao_hero,
    obter_pil_card_cinema_categoria,
    obter_pil_card_destaque_home,
    obter_pil_card_explorar,
    obter_pil_card_parada_roteiro,
    obter_pil_icone_calendario_3d,
    obter_pil_painel_glass,
    obter_pil_preview_proximo_mes,
    registrar_fontes,
)

# Metadados e notas editoriais em PT-BR (traduzidos dinamicamente via i18n)
METADADOS_LOCAIS: Dict[str, Dict[str, Any]] = {
    "ver-o-peso": {
        "rating": 4.8,
        "avaliacoes": "2.4k",
        "subtitulo": "A maior feira a céu aberto da América Latina • Foz do Guamá",
        "horario": "05h00 às 18h00 (Setor de peixes a partir das 03h00)",
        "melhor_horario": "Manhã cedo (07h às 09h30)",
        "preco_tag": "$ • Acessível / Entrada Gratuita",
        "destaque_tag": "Cultura & Gastronomia",
        "distancia": "0,5 km",
        "destaques_cards": [
            ("🥭", "Sabores Amazônicos", "Prove açaí fresco com peixe frito, tacacá, cupuaçu e queijos do Marajó."),
            ("🌿", "Bancas de Ervas e Cheiros", "Ervas medicinais tradicionais, banhos aromáticos e especiarias regionais."),
            ("⚓", "Mercado de Ferro (1901)", "Arquitetura histórica em ferro inglês ao lado dos barcos ribeirinhos."),
            ("📸", "Patrimônio Vivo", "Torres icônicas e feira vibrante às margens da Baía do Guajará."),
        ],
    },
    "estacao-das-docas": {
        "rating": 4.9,
        "avaliacoes": "3.1k",
        "subtitulo": "Galpões iluminados • Pôr do Sol, Bares e Vida Noturna no Guajará",
        "horario": "10h00 às 00h00 • Destaque Noturno a partir das 18h (Sex/Sáb até 01h00)",
        "melhor_horario": "Fim de tarde e Noite (17h30 às 23h30)",
        "preco_tag": "$$$ • Alto",
        "destaque_tag": "Vida Noturna & Gastronomia",
        "distancia": "0,9 km",
        "destaques_cards": [
            ("🌙", "Noite na Orla Iluminada", "Guindastes históricos iluminados, brisa da baía e música ao vivo à noite."),
            ("🍺", "Cervejaria Amazônica", "Chopes artesanais regionais com sabores como bacuri, priprioca e açaí."),
            ("🍽️", "Jantares na Baía", "Restaurantes renomados com pato no tucupi, filhote e frutos do mar."),
            ("🎶", "Anfiteatro & Lazer", "Programação cultural noturna, sorveterias regionais e passeio seguro."),
        ],
    },
    "bistro-guajara-noturno": {
        "rating": 4.9,
        "avaliacoes": "1.1k",
        "subtitulo": "Alta gastronomia amazônica noturna e coquetelaria autoral • Umarizal",
        "horario": "18h30 às 00h30 (Terça a Domingo — Exclusivo Noturno)",
        "melhor_horario": "Jantar & Música ao Vivo (20h00 às 23h00)",
        "preco_tag": "$$$ • Alto",
        "destaque_tag": "Gastronomia Noturna",
        "distancia": "2,3 km",
        "destaques_cards": [
            ("🍷", "Menu Noturno Amazônico", "Filhote na brasa, pato no tucupi, croquetes de maniçoba e sobremesas de cupuaçu."),
            ("🍸", "Bar de Jambu & Taperebá", "Carta autoral de drinques noturnos com cachaça de jambu e botânicos da floresta."),
            ("🎸", "Música Paraense ao Vivo", "Apresentações acústicas noturnas de carimbó contemporâneo e MPB amazônica."),
            ("✨", "Polo Gastronômico da Doca", "Localizado no Umarizal, coração da vida noturna gastronômica de Belém."),
        ],
    },
    "feliz-lusitania": {
        "rating": 4.9,
        "avaliacoes": "1.8k",
        "subtitulo": "Marco zero de fundação de Belém em 1616 • Fortaleza e Museus",
        "horario": "09h00 às 18h00 (Fecha às segundas)",
        "melhor_horario": "Tarde (16h30 para contemplar o pôr do sol)",
        "preco_tag": "$ (R$ 6 / Terça Grátis)",
        "destaque_tag": "Patrimônio IPHAN",
        "distancia": "1,4 km",
        "destaques_cards": [
            ("🌅", "Mirante 360° da Baía", "Panorama deslumbrante das embarcações ribeirinhas e o pôr do sol amazônico."),
            ("🏺", "Acervo e Memória Viva", "Cerâmicas marajoaras e vestígios de mais de 2.000 anos preservados."),
            ("🛡️", "Artilharia e Muralhas", "Baterias de canhões históricos voltados para a entrada do estuário."),
            ("🍲", "Cultura & Sabores", "Jardins e restaurante contíguo com o melhor da gastronomia regional."),
        ],
    },
    "mangal": {
        "rating": 4.8,
        "avaliacoes": "2.7k",
        "subtitulo": "Parque ecológico com borboletário gigante, farol e guarás",
        "horario": "08h00 às 18h00 (Fecha às segundas)",
        "melhor_horario": "Alimentação dos guarás às 11h15 e 15h00",
        "preco_tag": "$$ • Parque Grátis (Espaços R$ 5)",
        "destaque_tag": "Natureza & Fauna",
        "distancia": "2,8 km",
        "destaques_cards": [
            ("🦩", "Guarás Vermelhos", "Aves amazônicas soltas entre lagos e passarelas ecológicas."),
            ("🦋", "Borboletário & Orquidário", "Um dos maiores borboletários do Norte rodeado de espécies nativas."),
            ("🗼", "Farol Mirante de 47m", "Vista panorâmica elevada do Rio Guamá e do centro histórico."),
            ("🌿", "Flora Amazônica", "Trilhas sombreadas, vitórias-régias e espelhos d'água relaxantes."),
        ],
    },
    "teatro-da-paz": {
        "rating": 4.9,
        "avaliacoes": "1.4k",
        "subtitulo": "Joia neoclássica do Ciclo da Borracha na Praça da República",
        "horario": "Visitas guiadas: Terça a Domingo de hora em hora",
        "melhor_horario": "Tarde (15h00 — climatizado durante a chuva)",
        "preco_tag": "$$ (R$ 10 inteira / R$ 5 meia)",
        "destaque_tag": "Arquitetura Imperial",
        "distancia": "1,8 km",
        "destaques_cards": [
            ("🎭", "Nobreza Neoclássica", "Escadarias em mármore de Carrara, lustres franceses e folhas de ouro."),
            ("🎶", "Acústica de Ópera", "Salão histórico em ferradura com programação sinfônica e lírica."),
            ("🎨", "Afrescos Amazônicos", "Pinturas no teto exaltando a mitologia e a natureza da Amazônia."),
            ("🏛️", "Visitas Guiadas", "Imersão na história da Belle Époque paraense do século XIX."),
        ],
    },
    "praca-republica": {
        "rating": 4.7,
        "avaliacoes": "950",
        "subtitulo": "Coração arborizado com mangueiras centenárias e feira aos domingos",
        "horario": "Acesso livre 24 horas",
        "melhor_horario": "Domingo de manhã (Feirinha de artesanato)",
        "preco_tag": "$ • Gratuito",
        "destaque_tag": "Caminhada & Lazer",
        "distancia": "1,7 km",
        "destaques_cards": [
            ("🌳", "Túnel de Mangueiras", "Sombra fresca sob árvores centenárias no coração de Belém."),
            ("🛍️", "Feirinha de Domingo", "Artesanato paraense, cerâmica marajoara e comidas típicas."),
            ("🗿", "Monumento à República", "Esculturas históricas em mármore cercadas por jardins."),
            ("☕", "Vida Urbana & Cultura", "Em frente ao Theatro da Paz e próxima a cafés tradicionais."),
        ],
    },
    "ilha-combu": {
        "rating": 4.8,
        "avaliacoes": "1.9k",
        "subtitulo": "Polo gastronômico ribeirinho e cultivo artesanal de cacau nativo",
        "horario": "Barcos das 09h00 às 18h00 (Praça Princesa Isabel)",
        "melhor_horario": "Almoço de sábado ou domingo (11h às 16h)",
        "preco_tag": "$$ • Médio",
        "destaque_tag": "Ribeirinho & Cacau",
        "distancia": "4,2 km (barco)",
        "destaques_cards": [
            ("🍫", "Chocolate da Floresta", "Visite produções familiares de cacau orgânico nativo do Combu."),
            ("🚤", "Travessia de 15 min", "Navegação cênica pelo Rio Guamá observando palafitas e igarapés."),
            ("🐟", "Decks sobre o Rio", "Restaurantes ribeirinhos com peixe fresco, caranguejo e açaí puro."),
            ("🌴", "Trilhas de Várzea", "Contato com samaúmas gigantes e vegetação típica da várzea amazônica."),
        ],
    },
    "basilica-nazare": {
        "rating": 4.9,
        "avaliacoes": "2.1k",
        "subtitulo": "Santuário de Nossa Senhora de Nazaré e ápice do Círio",
        "horario": "06h00 às 20h00 diariamente",
        "melhor_horario": "Início da manhã ou final da tarde",
        "preco_tag": "$ • Gratuito",
        "destaque_tag": "Fé & Tradição",
        "distancia": "3,1 km",
        "destaques_cards": [
            ("⛪", "Arquitetura Romana", "Mármores policromados, mosaicos venezianos e vitrais europeus."),
            ("🕯️", "Berço do Círio de Nazaré", "Centro espiritual da maior procissão mariana do Brasil."),
            ("🏛️", "Praça Santuário", "Espaço arborizado com exposições e centro cultural anexo."),
            ("🎵", "Acústica e Contemplação", "Órgão monumental e ambiente de serenidade durante todo o dia."),
        ],
    },
}


class BelemNaMaoApp(ctk.CTk):
    LARGURA = 1220
    ALTURA = 800

    def __init__(self, usuario: Optional[Dict[str, Any]] = None, on_logout: Optional[Any] = None, on_open_admin: Optional[Any] = None):
        super().__init__()
        self.usuario = usuario or {"id": 1, "nome": "Turista", "usuario": "turista"}
        self.usuario_id = self.usuario.get("id", 1)
        self.on_logout = on_logout
        self.on_open_admin = on_open_admin

        self.title(t("app_title"))
        self.geometry(f"{self.LARGURA}x{self.ALTURA}")
        self.minsize(1060, 660)
        self.configure(fg_color=BG)
        registrar_fontes()
        aplicar_icone_janela(self)

        # Estado da Aplicação (chaves canônicas independentes de idioma)
        self.locais = carregar_locais()
        self.roteiro = carregar_roteiro(usuario_id=self.usuario_id)
        self.aba_atual = "inicio"
        self._local_detalhe_atual: Optional[Dict[str, Any]] = None
        self._voltar_detalhe_atual = None

        # Filtros de Catálogo (chaves canônicas)
        self.f_texto = ""
        self.f_categoria = "Todas"
        self.f_preco = "Qualquer"
        self.f_bairro = "Todos"

        # Filtros da Tela "Mais Visitados" (Top 3 por Categoria)
        self.ranking_categoria = "Todas"

        # Estado persistente do Checklist em "Meu Roteiro"
        self._checklist_estado: List[bool] = [True, True, True, False]

        # Cache de telas para navegação instantânea entre abas
        self._telas_cache: Dict[str, ctk.CTkFrame] = {}

        self._centralizar()
        self._configurar_grid()
        self._criar_topo_navbar()

        # Container Principal com Troca Dinâmica de Telas
        self.conteudo = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.conteudo.grid(row=1, column=0, sticky="nsew")

        # Rodapé Discreto com Seletor de Idioma (PT-BR, EN, ES)
        self._criar_rodape_idiomas()

        self.mostrar_inicio()

    def _centralizar(self):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = max(0, (sw - self.LARGURA) // 2)
        y = max(0, (sh - self.ALTURA) // 2)
        self.geometry(f"{self.LARGURA}x{self.ALTURA}+{x}+{y}")

    def _configurar_grid(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)  # Navbar Superior
        self.grid_rowconfigure(1, weight=1)  # Conteúdo da Página
        self.grid_rowconfigure(2, weight=0)  # Rodapé Discreto (Idiomas)

    # ==================================================================
    # 1. Barra de Navegação Superior Limpa e Rodapé de Idiomas
    # ==================================================================
    def _criar_topo_navbar(self):
        self.navbar = ctk.CTkFrame(
            self,
            fg_color=NAV_BG,
            height=60,
            corner_radius=0,
            border_width=1,
            border_color=LINE_LIGHT,
        )
        self.navbar.grid(row=0, column=0, sticky="ew")
        self.navbar.grid_propagate(False)

        inner = ctk.CTkFrame(self.navbar, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=24)

        # Esquerda: Logo em destaque (sem subtítulo)
        esquerda = ctk.CTkFrame(inner, fg_color="transparent")
        esquerda.pack(side="left", fill="y")

        logo_box = ctk.CTkFrame(esquerda, fg_color="transparent", cursor="hand2")
        logo_box.pack(side="left", pady=10)
        logo_box.bind("<Button-1>", lambda _e: self.mostrar_inicio())

        self.btn_emblema = self._criar_botao_degrade(
            logo_box,
            "__logo_belem__",
            38,
            38,
            estilo="primary",
            raio=10,
            command=self.mostrar_inicio,
        )
        self.btn_emblema.pack(side="left", padx=(0, 12))

        brand_top = ctk.CTkFrame(logo_box, fg_color="transparent")
        brand_top.pack(side="left", pady=4)
        lbl_b1 = ctk.CTkLabel(brand_top, text="Belém", font=fonte_titulo(22, "bold"), text_color=TEXT_TITLE)
        lbl_b1.pack(side="left")
        lbl_b2 = ctk.CTkLabel(brand_top, text="NaMão", font=fonte_titulo(22, "bold"), text_color=ACCENT_ORANGE)
        lbl_b2.pack(side="left")

        for w in (brand_top, lbl_b1, lbl_b2):
            w.bind("<Button-1>", lambda _e: self.mostrar_inicio())

        # Centro: Menu de Navegação Principal
        centro = ctk.CTkFrame(inner, fg_color="transparent")
        centro.pack(side="left", expand=True)

        self.nav_botoes: Dict[str, ctk.CTkButton] = {}
        itens_nav = [
            ("inicio", "nav_inicio", self.mostrar_inicio),
            ("explorar", "nav_explorar", self.mostrar_explorar),
            ("roteiro", "nav_roteiro", self.mostrar_roteiro),
            ("ranking", "nav_ranking", self.mostrar_mais_visitados),
        ]

        nav_pill_container = ctk.CTkFrame(
            centro,
            fg_color=PANEL_SUBTLE,
            corner_radius=12,
            border_width=1,
            border_color=LINE_LIGHT,
        )
        nav_pill_container.pack(pady=10)

        for chave, i18n_key, cmd in itens_nav:
            btn = self._criar_botao_degrade(
                nav_pill_container,
                t(i18n_key),
                110,
                32,
                estilo="primary" if chave == self.aba_atual else "glass",
                raio=9,
                command=cmd,
            )
            btn.pack(side="left", padx=3, pady=3)
            self.nav_botoes[chave] = btn

        # Direita: Busca rápida + Tema + Usuário + Sair
        direita = ctk.CTkFrame(inner, fg_color="transparent")
        direita.pack(side="right", fill="y", pady=12)

        self.entry_busca_nav = ctk.CTkEntry(
            direita,
            width=164,
            height=34,
            corner_radius=17,
            fg_color=CARD_GLASS,
            border_width=1,
            border_color=LINE,
            text_color=TEXT,
            placeholder_text=t("busca_rapida_placeholder"),
            placeholder_text_color=TEXT_LIGHT,
            font=fonte(12),
        )
        self.entry_busca_nav.pack(side="left", padx=(0, 8))
        self.entry_busca_nav.bind("<Return>", lambda _e: self._buscar_rapido_nav())

        modo_atual = self._modo_atual()
        icone_tema = "☀️" if modo_atual == "dark" else "🌙"
        self.btn_tema = self._criar_botao_degrade(
            direita,
            icone_tema,
            38,
            34,
            estilo="glass",
            raio=10,
            command=self._alternar_modo_escuro,
        )
        self.btn_tema.pack(side="left", padx=(0, 8))

        nome_user = self.usuario.get("nome", "Turista").split()[0]
        self.lbl_ola_user = ctk.CTkLabel(
            direita,
            text=t("ola_usuario", nome=nome_user),
            font=fonte(11, "bold"),
            text_color=TEXT_MUTED,
        )
        self.lbl_ola_user.pack(side="left", padx=(2, 8))

        self.btn_admin_nav = self._criar_botao_degrade(
            direita,
            "Admin",
            68,
            34,
            estilo="accent",
            raio=10,
            command=self._abrir_painel_admin,
        )
        self.btn_admin_nav.pack(side="left", padx=(0, 6))

        self.btn_sair_nav = self._criar_botao_degrade(
            direita,
            t("btn_sair"),
            74,
            34,
            estilo="glass",
            raio=10,
            command=self._fazer_logout,
        )
        self.btn_sair_nav.pack(side="left")

    def _modo_atual(self) -> str:
        return "light" if ctk.get_appearance_mode().lower() == "light" else "dark"

    def _criar_botao_degrade(
        self,
        master,
        texto: str,
        largura: int,
        altura: int,
        estilo: str = "primary",
        raio: int = 10,
        command=None,
    ) -> ctk.CTkButton:
        """Cria um CTkButton com fundo em degradê real (Pillow RGBA) e transição suave no hover."""
        modo = self._modo_atual()
        w_i, h_i, r_i = max(28, int(largura)), max(24, int(altura)), int(raio)
        img_n = obter_ctk_botao_degrade(texto, w_i, h_i, estilo=estilo, hover=False, modo=modo, raio=r_i)
        img_h = obter_ctk_botao_degrade(texto, w_i, h_i, estilo=estilo, hover=True, modo=modo, raio=r_i)
        btn = ctk.CTkButton(
            master,
            text="",
            image=img_n,
            width=w_i,
            height=h_i,
            corner_radius=0,
            border_width=0,
            fg_color="transparent",
            hover=False,
            command=command,
            cursor="hand2",
        )
        btn._deg_cfg = {
            "texto": texto,
            "largura": w_i,
            "altura": h_i,
            "estilo": estilo,
            "raio": r_i,
        }
        btn._deg_imgs = (img_n, img_h)
        btn.bind("<Enter>", lambda _e, b=btn: b.winfo_exists() and b.configure(image=b._deg_imgs[1]))
        btn.bind("<Leave>", lambda _e, b=btn: b.winfo_exists() and b.configure(image=b._deg_imgs[0]))
        return btn

    def _atualizar_botao_degrade(
        self,
        btn: ctk.CTkButton,
        texto: Optional[str] = None,
        estilo: Optional[str] = None,
        largura: Optional[int] = None,
        altura: Optional[int] = None,
    ) -> None:
        """Atualiza texto, estilo ou tema de um botão em degradê mantendo seus eventos de hover."""
        cfg = getattr(btn, "_deg_cfg", None)
        if cfg is None or not btn.winfo_exists():
            return
        if texto is not None:
            cfg["texto"] = texto
        if estilo is not None:
            cfg["estilo"] = estilo
        if largura is not None:
            cfg["largura"] = max(28, int(largura))
        if altura is not None:
            cfg["altura"] = max(24, int(altura))
        modo = self._modo_atual()
        img_n = obter_ctk_botao_degrade(
            cfg["texto"], cfg["largura"], cfg["altura"], estilo=cfg["estilo"], hover=False, modo=modo, raio=cfg["raio"]
        )
        img_h = obter_ctk_botao_degrade(
            cfg["texto"], cfg["largura"], cfg["altura"], estilo=cfg["estilo"], hover=True, modo=modo, raio=cfg["raio"]
        )
        btn._deg_imgs = (img_n, img_h)
        btn.configure(width=cfg["largura"], height=cfg["altura"], image=img_n)

    def _criar_rodape_idiomas(self):
        """Cria um rodapé discreto e acessível com seletor de idioma (PT-BR, EN, ES)."""
        self.footer = ctk.CTkFrame(self, fg_color=NAV_BG, height=46, corner_radius=0, border_width=1, border_color=LINE_LIGHT)
        self.footer.grid(row=2, column=0, sticky="ew")
        self.footer.grid_propagate(False)
        self.footer.pack_propagate(False)

        inner = ctk.CTkFrame(self.footer, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=(28, 42))

        lang_box = ctk.CTkFrame(inner, fg_color="transparent")
        lang_box.pack(side="left", fill="y")

        self.lbl_idioma_rodape = ctk.CTkLabel(
            lang_box,
            text=f"🌐 {t('idioma_label')}",
            font=fonte(11, "bold"),
            text_color=TEXT_MUTED,
        )
        self.lbl_idioma_rodape.pack(side="left", padx=(0, 8))

        self.lang_botoes: Dict[str, ctk.CTkButton] = {}
        idioma_ativo = get_idioma()
        for codigo in IDIOMAS_DISPONIVEIS:
            ativo = codigo == idioma_ativo
            btn = self._criar_botao_degrade(
                lang_box,
                ROTULOS_IDIOMA[codigo],
                56,
                26,
                estilo="primary" if ativo else "glass",
                raio=6,
                command=lambda c=codigo: self._alterar_idioma(c),
            )
            btn.pack(side="left", padx=3)
            self.lang_botoes[codigo] = btn

    def _atualizar_textos_fixos(self):
        """Atualiza imediatamente todos os textos e gradientes da barra superior e rodapé."""
        self.title(t("app_title"))
        if hasattr(self, "btn_emblema"):
            self._atualizar_botao_degrade(self.btn_emblema)
        if hasattr(self, "lbl_clima") and self.lbl_clima.winfo_exists():
            self.lbl_clima.configure(text=t("clima_badge"))
        if hasattr(self, "lbl_mare") and self.lbl_mare.winfo_exists():
            self.lbl_mare.configure(text=t("mare_badge"))

        mapa_nav = {
            "inicio": "nav_inicio",
            "explorar": "nav_explorar",
            "roteiro": "nav_roteiro",
            "ranking": "nav_ranking",
        }
        for chave, i18n_key in mapa_nav.items():
            if chave in self.nav_botoes:
                self._atualizar_botao_degrade(
                    self.nav_botoes[chave],
                    texto=t(i18n_key),
                    estilo="primary" if chave == self.aba_atual else "glass",
                )

        self.entry_busca_nav.configure(placeholder_text=t("busca_rapida_placeholder"))
        if hasattr(self, "btn_salvos_pill"):
            self.btn_salvos_pill.configure(text=t("btn_salvos_nav", n=len(self.roteiro)))

        modo_atual = self._modo_atual()
        self._atualizar_botao_degrade(self.btn_tema, texto="☀️" if modo_atual == "dark" else "🌙")

        nome_user = self.usuario.get("nome", "Turista").split()[0]
        self.lbl_ola_user.configure(text=t("ola_usuario", nome=nome_user))
        if hasattr(self, "btn_admin_nav"):
            self._atualizar_botao_degrade(self.btn_admin_nav, texto="Admin")
        self._atualizar_botao_degrade(self.btn_sair_nav, texto=t("btn_sair"))

        self.lbl_idioma_rodape.configure(text=f"🌐 {t('idioma_label')}")
        if hasattr(self, "_btn_guia_flutuante") and self._btn_guia_flutuante.winfo_exists():
            self._btn_guia_flutuante.configure(text=f"  {t('chat_btn_label')}")
        if hasattr(self, "_painel_chat_guia") and self._painel_chat_guia is not None and self._painel_chat_guia.winfo_exists():
            self._fechar_painel_chat_guia()
            self._abrir_painel_chat_guia()

        idioma_ativo = get_idioma()
        for codigo, btn in self.lang_botoes.items():
            ativo = codigo == idioma_ativo
            self._atualizar_botao_degrade(btn, estilo="primary" if ativo else "glass")

    def _buscar_rapido_nav(self):
        """Dispara busca rápida a partir da barra superior direto na aba Explorar."""
        termo = self.entry_busca_nav.get().strip()
        self.f_categoria = "Todas"
        self.f_texto = termo
        self.mostrar_explorar()

    def _alterar_idioma(self, codigo: str):
        """Alterna o idioma em tempo real mantendo estado, tela atual e dados."""
        if get_idioma() == codigo:
            return
        set_idioma(codigo)
        self._invalidar_cache_telas()
        self._atualizar_textos_fixos()

        if self.aba_atual == "inicio":
            self.mostrar_inicio()
        elif self.aba_atual == "explorar":
            self.mostrar_explorar()
        elif self.aba_atual == "roteiro":
            self.mostrar_roteiro()
        elif self.aba_atual == "ranking":
            self.mostrar_mais_visitados()
        elif self.aba_atual == "locais_alta":
            self.mostrar_locais_em_alta()
        elif self.aba_atual == "calendario":
            self.mostrar_calendario_para()
        elif self.aba_atual == "detalhes" and self._local_detalhe_atual is not None:
            self.mostrar_detalhes(self._local_detalhe_atual, voltar=self._voltar_detalhe_atual)
        else:
            self.mostrar_inicio()

        self._toast(t("toast_idioma"), cor_bg=PRIMARY)

    def _alternar_modo_escuro(self):
        """Alterna reativamente entre Modo Claro e Modo Escuro."""
        modo_atual = ctk.get_appearance_mode().lower()
        if modo_atual == "dark":
            ctk.set_appearance_mode("light")
            self._toast(t("toast_tema_claro"))
        else:
            ctk.set_appearance_mode("dark")
            self._toast(t("toast_tema_escuro"), cor_bg=TERTIARY_CONTAINER)

        # Atualiza gradientes do header/footer e recria as telas para o novo tema
        self._atualizar_textos_fixos()
        self._invalidar_cache_telas()
        if self.aba_atual == "inicio":
            self.mostrar_inicio()
        elif self.aba_atual == "explorar":
            self.mostrar_explorar()
        elif self.aba_atual == "roteiro":
            self.mostrar_roteiro()
        elif self.aba_atual == "ranking":
            self.mostrar_mais_visitados()
        elif self.aba_atual == "locais_alta":
            self.mostrar_locais_em_alta()
        elif self.aba_atual == "calendario":
            self.mostrar_calendario_para()
        elif self.aba_atual == "detalhes" and self._local_detalhe_atual is not None:
            self.mostrar_detalhes(self._local_detalhe_atual, voltar=self._voltar_detalhe_atual)

    def _fazer_logout(self):
        """Encerra a sessão e retorna à tela de login."""
        if self.on_logout:
            self.on_logout()
        else:
            self.destroy()

    def _abrir_painel_admin(self):
        """Abre o Painel Admin (DataInsight) encerrando a janela atual com segurança."""
        if self.on_open_admin:
            self.on_open_admin()

    def _marcar_aba_ativa(self, chave_aba: str):
        """Atualiza a aparência em degradê dos botões de navegação para a aba selecionada."""
        self.aba_atual = chave_aba
        for chave, btn in self.nav_botoes.items():
            ativo = chave == chave_aba
            self._atualizar_botao_degrade(btn, estilo="primary" if ativo else "glass")
        if hasattr(self, "btn_salvos_pill"):
            self.btn_salvos_pill.configure(text=t("btn_salvos_nav", n=len(self.roteiro)))
        self._atualizar_visibilidade_guia_flutuante(chave_aba == "ranking")

    # ==================================================================
    # Assistente Flutuante "Pergunte ao Guia" (Exclusivo de Mais Visitados)
    # ==================================================================
    def _atualizar_visibilidade_guia_flutuante(self, exibir: bool):
        """Exibe o botão flutuante do assistente apenas na aba Mais Visitados; oculta e fecha chat nas demais."""
        if not exibir:
            self._fechar_painel_chat_guia()
            if hasattr(self, "_btn_guia_flutuante") and self._btn_guia_flutuante.winfo_exists():
                self._btn_guia_flutuante.place_forget()
            return

        if not hasattr(self, "_btn_guia_flutuante") or not self._btn_guia_flutuante.winfo_exists():
            avatar_btn = obter_avatar_guia_3d(34)
            self._btn_guia_flutuante = ctk.CTkButton(
                self,
                text=f"  {t('chat_btn_label')}",
                image=avatar_btn,
                compound="left",
                height=48,
                corner_radius=24,
                fg_color=("#FFFFFF", "#161f33"),
                hover_color=("#FFF7ED", "#1f2b47"),
                border_width=2,
                border_color="#FF5C38",
                text_color=TEXT_TITLE,
                font=fonte(13, "bold"),
                cursor="hand2",
                command=self._alternar_painel_chat_guia,
            )
        else:
            self._btn_guia_flutuante.configure(text=f"  {t('chat_btn_label')}")

        self._btn_guia_flutuante.place(relx=1.0, rely=1.0, x=-24, y=-58, anchor="se")
        self._btn_guia_flutuante.lift()

    def _alternar_painel_chat_guia(self):
        painel = getattr(self, "_painel_chat_guia", None)
        if painel is not None and painel.winfo_exists():
            self._fechar_painel_chat_guia()
        else:
            self._abrir_painel_chat_guia()

    def _fechar_painel_chat_guia(self):
        painel = getattr(self, "_painel_chat_guia", None)
        if painel is not None and painel.winfo_exists():
            painel.destroy()
        self._painel_chat_guia = None

    def _abrir_painel_chat_guia(self):
        """Abre o painel flutuante de chat do Guia BelémNaMão no canto inferior direito."""
        self._fechar_painel_chat_guia()

        painel = ctk.CTkFrame(
            self,
            width=384,
            height=490,
            corner_radius=18,
            fg_color=("#FFFFFF", "#111827"),
            border_width=1,
            border_color=("#CBD5E1", "#2b3954"),
        )
        painel.pack_propagate(False)
        painel.place(relx=1.0, rely=1.0, x=-24, y=-58, anchor="se")
        painel.lift()
        self._painel_chat_guia = painel

        # Cabeçalho do chat
        hdr = ctk.CTkFrame(
            painel,
            fg_color=("#F8FAFC", "#161f33"),
            corner_radius=16,
            height=62,
        )
        hdr.pack(fill="x", padx=8, pady=(8, 4))
        hdr.pack_propagate(False)

        ctk.CTkLabel(hdr, text="", image=obter_avatar_guia_3d(38)).pack(side="left", padx=(12, 10))
        hdr_txt = ctk.CTkFrame(hdr, fg_color="transparent")
        hdr_txt.pack(side="left", fill="both", expand=True, pady=8)
        ctk.CTkLabel(hdr_txt, text=t("chat_titulo"), font=fonte_titulo(14, "bold"), text_color=TEXT_TITLE).pack(anchor="w")
        ctk.CTkLabel(hdr_txt, text=t("chat_subtitulo"), font=fonte(11), text_color=TEXT_MUTED).pack(anchor="w")

        ctk.CTkButton(
            hdr,
            text="✕",
            width=30,
            height=30,
            corner_radius=15,
            fg_color="transparent",
            hover_color=("#E2E8F0", "#26324d"),
            text_color=TEXT_MUTED,
            font=fonte(13, "bold"),
            command=self._fechar_painel_chat_guia,
        ).pack(side="right", padx=10)

        # Histórico com scroll
        self._chat_scroll = ctk.CTkScrollableFrame(
            painel,
            fg_color="transparent",
            corner_radius=0,
        )
        self._chat_scroll.pack(fill="both", expand=True, padx=10, pady=(4, 6))

        # Boas-vindas
        self._adicionar_bolha_chat(t("chat_boas_vindas"), usuario=False)

        # 3 Perguntas sugeridas clicáveis
        sug_wrap = ctk.CTkFrame(self._chat_scroll, fg_color="transparent")
        sug_wrap.pack(fill="x", pady=(2, 8))
        for k_sug in ("chat_sug_1", "chat_sug_2", "chat_sug_3"):
            txt_sug = t(k_sug)
            ctk.CTkButton(
                sug_wrap,
                text=f"💬  {txt_sug}",
                height=32,
                corner_radius=12,
                anchor="w",
                fg_color=("#FFF7ED", "#1b253b"),
                hover_color=("#FFEDD5", "#263554"),
                border_width=1,
                border_color=("#FDBA74", "#3b4c6e"),
                text_color=("#C2410C", "#FDBA74"),
                font=fonte(12, "bold"),
                cursor="hand2",
                command=lambda p=txt_sug: self._enviar_pergunta_chat(p),
            ).pack(fill="x", pady=3)

        # Barra de entrada + botão Enviar
        inp_bar = ctk.CTkFrame(painel, fg_color="transparent")
        inp_bar.pack(fill="x", padx=10, pady=(4, 10))

        self._chat_entry = ctk.CTkEntry(
            inp_bar,
            height=38,
            corner_radius=12,
            fg_color=("#F1F5F9", "#192338"),
            border_color=LINE,
            text_color=TEXT_TITLE,
            placeholder_text=t("chat_placeholder"),
            placeholder_text_color=TEXT_LIGHT,
            font=fonte(12),
        )
        self._chat_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self._chat_entry.bind("<Return>", lambda _e: self._enviar_pergunta_chat())

        self._criar_botao_degrade(
            inp_bar,
            t("chat_btn_enviar"),
            76,
            38,
            estilo="primary",
            raio=12,
            command=self._enviar_pergunta_chat,
        ).pack(side="right")

        self._chat_entry.focus_set()

    def _adicionar_bolha_chat(self, texto: str, usuario: bool = False):
        if not hasattr(self, "_chat_scroll") or not self._chat_scroll.winfo_exists():
            return
        row = ctk.CTkFrame(self._chat_scroll, fg_color="transparent")
        row.pack(fill="x", pady=4)
        bolha = ctk.CTkFrame(
            row,
            fg_color="#FF5C38" if usuario else ("#F1F5F9", "#192338"),
            corner_radius=14,
            border_width=0 if usuario else 1,
            border_color=LINE,
        )
        bolha.pack(side="right" if usuario else "left", padx=(36, 2) if usuario else (2, 24))
        ctk.CTkLabel(
            bolha,
            text=texto,
            font=fonte(12),
            text_color="#FFFFFF" if usuario else TEXT_TITLE,
            wraplength=286,
            justify="left",
            anchor="w",
            padx=12,
            pady=8,
        ).pack()
        self._chat_scroll.update_idletasks()
        try:
            self._chat_scroll._parent_canvas.yview_moveto(1.0)
        except Exception:
            pass

    def _enviar_pergunta_chat(self, texto_forcado: Optional[str] = None):
        if texto_forcado is not None:
            pergunta = texto_forcado.strip()
        elif hasattr(self, "_chat_entry") and self._chat_entry.winfo_exists():
            pergunta = self._chat_entry.get().strip()
            self._chat_entry.delete(0, "end")
        else:
            return
        if not pergunta:
            return
        self._adicionar_bolha_chat(pergunta, usuario=True)
        resposta = responder_pergunta_guia(pergunta)
        self._adicionar_bolha_chat(resposta, usuario=False)

    def _invalidar_cache_telas(self):
        """Remove telas em cache quando o idioma ou o roteiro é alterado."""
        for frame in self._telas_cache.values():
            if frame.winfo_exists():
                frame.destroy()
        self._telas_cache.clear()

    def _exibir_frame_tela(self, frame: ctk.CTkFrame):
        """Oculta os outros frames filhos e exibe apenas o frame desejado sem recriar widgets."""
        for child in self.conteudo.winfo_children():
            if child is not frame:
                child.pack_forget()
        frame.pack(fill="both", expand=True)

    def _limpar_conteudo(self):
        """Remove apenas widgets temporários (fora do cache de abas) do container principal."""
        cached = set(self._telas_cache.values())
        for w in self.conteudo.winfo_children():
            if w in cached:
                w.pack_forget()
            else:
                w.destroy()

    def _criar_rolagem_com_degrade(self, master=None) -> ctk.CTkScrollableFrame:
        """Cria um CTkScrollableFrame com fundo em degradê noturno contínuo no canvas pai."""
        modo = "light" if ctk.get_appearance_mode().lower() == "light" else "dark"
        bg_fallback = "#F8FAFC" if modo == "light" else "#060b14"

        parent = master if master is not None else self.conteudo
        rolagem = ctk.CTkScrollableFrame(parent, fg_color="transparent", corner_radius=0)
        parent_canvas = getattr(rolagem, "_parent_canvas", None)
        if parent_canvas is not None:
            parent_canvas.configure(bg=bg_fallback)
            parent_canvas._bg_photo = None
            parent_canvas._bg_size = (0, 0)
            parent_canvas._bg_resize_job = None
            parent_canvas._bg_item = None

            def _aplicar_fundo_canvas(w_vis: int, h_vis: int):
                w_vis = max(320, int(w_vis))
                h_vis = max(240, int(h_vis))
                if parent_canvas._bg_size == (w_vis, h_vis):
                    return
                bg_pil = obter_fundo_degrade_inicio(w_vis, h_vis, modo=modo)
                parent_canvas._bg_photo = ImageTk.PhotoImage(bg_pil)
                parent_canvas._bg_size = (w_vis, h_vis)
                if parent_canvas._bg_item is None:
                    parent_canvas._bg_item = parent_canvas.create_image(
                        0, 0, anchor="nw", image=parent_canvas._bg_photo
                    )
                else:
                    parent_canvas.itemconfigure(parent_canvas._bg_item, image=parent_canvas._bg_photo)
                parent_canvas.tag_lower(parent_canvas._bg_item)

            def _ao_redim_scroll(event):
                if parent_canvas._bg_item is not None:
                    parent_canvas.coords(
                        parent_canvas._bg_item,
                        parent_canvas.canvasx(0),
                        parent_canvas.canvasy(0),
                    )
                if parent_canvas._bg_resize_job is not None:
                    parent_canvas.after_cancel(parent_canvas._bg_resize_job)
                parent_canvas._bg_resize_job = parent_canvas.after(
                    60, lambda w=event.width, h=event.height: _aplicar_fundo_canvas(w, h)
                )

            def _ao_rolar_canvas(_e=None):
                if parent_canvas._bg_item is not None:
                    parent_canvas.coords(
                        parent_canvas._bg_item,
                        parent_canvas.canvasx(0),
                        parent_canvas.canvasy(0),
                    )

            w_ini = max(960, self.winfo_width() or 1280)
            h_ini = max(580, (self.winfo_height() - 120) or 700)
            _aplicar_fundo_canvas(w_ini, h_ini)
            parent_canvas.bind("<Configure>", _ao_redim_scroll, add="+")
            parent_canvas.bind("<MouseWheel>", _ao_rolar_canvas, add="+")

        return rolagem

    def _toast(self, mensagem: str, cor_bg: str = PRIMARY):
        """Exibe uma notificação flutuante elegante no canto inferior."""
        toast = ctk.CTkFrame(self, fg_color=cor_bg, corner_radius=14, border_width=1, border_color=LINE)
        toast.place(relx=0.98, rely=0.92, anchor="se")

        ctk.CTkLabel(
            toast,
            text=f"  {mensagem}  ",
            font=fonte(13, "bold"),
            text_color="#FFFFFF",
            padx=14,
            pady=10,
        ).pack()

        self.after(2800, toast.destroy)

    def _no_roteiro(self, local: Dict[str, Any]) -> bool:
        return any(i.get("id") == local.get("id") for i in self.roteiro)

    # ==================================================================
    # 2. Tela Início (Fundo Degradê em Canvas + Grid 3x2 Amplo e Imersivo)
    # ==================================================================
    def mostrar_inicio(self):
        self._marcar_aba_ativa("inicio")
        if "inicio" in self._telas_cache and self._telas_cache["inicio"].winfo_exists():
            self._exibir_frame_tela(self._telas_cache["inicio"])
            return

        self._limpar_conteudo()
        modo = "light" if ctk.get_appearance_mode().lower() == "light" else "dark"
        bg_fallback = "#F8FAFC" if modo == "light" else "#070b14"

        tela_inicio = ctk.CTkFrame(self.conteudo, fg_color=bg_fallback, corner_radius=0)
        self._telas_cache["inicio"] = tela_inicio
        self._exibir_frame_tela(tela_inicio)

        canvas = tk.Canvas(tela_inicio, highlightthickness=0, bd=0, bg=bg_fallback)
        canvas.pack(fill="both", expand=True)

        try:
            escala = max(1.0, float(self._get_window_scaling()))
        except Exception:
            escala = 1.0

        # Dimensões iniciais em pixels físicos do Canvas
        win_w = max(960, self.winfo_width() or int(1280 * escala))
        win_h = max(580, (self.winfo_height() - int(130 * escala)) or int(680 * escala))

        margin_x = int(26 * escala)
        gap_x = int(14 * escala)
        gap_y = int(14 * escala)

        # Bloco Hero compacto para maximizar espaço dos cards
        btn_w1 = int(166 * escala)
        btn_w2 = int(178 * escala)
        btn_h = int(34 * escala)
        btn_gap = int(10 * escala)

        h_hero_tit = int(32 * escala)
        h_gap_tit_btn = int(8 * escala)
        h_gap_btn_sec = int(12 * escala)
        h_sec_tit = int(22 * escala)
        h_gap_sec_grid = int(10 * escala)
        hero_block_h = h_hero_tit + h_gap_tit_btn + btn_h + h_gap_btn_sec + h_sec_tit + h_gap_sec_grid

        def _calcular_dimensoes_cards(w_vis: int, h_vis: int):
            cw_calc = (w_vis - 2 * margin_x - 2 * gap_x) // 3
            cw_calc = max(int(290 * escala), cw_calc)
            avail_h = h_vis - hero_block_h - int(22 * escala) - gap_y
            ch_calc = max(int(175 * escala), min(avail_h // 2, int(cw_calc * 0.62)))
            return cw_calc, ch_calc

        cw_init, ch_init = _calcular_dimensoes_cards(win_w, win_h)

        # Fontes Tk proporcionais ao DPI (Plus Jakarta Sans para títulos)
        f_hero = tkfont.Font(family=FONT_TITULO, size=-int(26 * escala), weight="bold")
        f_sub_h = tkfont.Font(family=FONT_TITULO, size=-int(17 * escala), weight="bold")

        cor_tit1 = "#0F172A" if modo == "light" else "#FFFFFF"
        cor_tit2 = "#EA580C" if modo == "light" else "#ff784e"

        # Referências de PhotoImage mantidas no Canvas para evitar coleta de lixo do Tk
        canvas._btn_photos = []
        canvas._card_photos = []
        canvas._bg_photo = None
        canvas._resize_job = None
        canvas._bg_size = (0, 0)
        canvas._card_size = (cw_init, ch_init)
        canvas._scroll_y = 0
        canvas._max_scroll = 0

        # 1. Fundo em degradê inicial
        bg_pil = obter_fundo_degrade_inicio(win_w, win_h, modo=modo)
        canvas._bg_photo = ImageTk.PhotoImage(bg_pil)
        canvas._bg_size = (win_w, win_h)
        bg_item = canvas.create_image(0, 0, anchor="nw", image=canvas._bg_photo)

        # 2. Título Hero compacto em dois tons
        t1_txt = t("hero_titulo_parte1")
        t2_txt = t("hero_titulo_parte2")
        w_t1 = f_hero.measure(t1_txt)
        w_t2 = f_hero.measure(t2_txt)
        item_t1 = canvas.create_text(0, 0, text=t1_txt, font=f_hero, fill=cor_tit1, anchor="w")
        item_t2 = canvas.create_text(0, 0, text=t2_txt, font=f_hero, fill=cor_tit2, anchor="w")

        # 3. Botões CTA Hero (RGBA transparentes sobre o degradê)
        ph_b1_n = ImageTk.PhotoImage(obter_pil_botao_hero(t("hero_btn_roteiro"), btn_w1, btn_h, True, False, modo, int(11 * escala)))
        ph_b1_h = ImageTk.PhotoImage(obter_pil_botao_hero(t("hero_btn_roteiro"), btn_w1, btn_h, True, True, modo, int(11 * escala)))
        ph_b2_n = ImageTk.PhotoImage(obter_pil_botao_hero(t("hero_btn_explorar"), btn_w2, btn_h, False, False, modo, int(11 * escala)))
        ph_b2_h = ImageTk.PhotoImage(obter_pil_botao_hero(t("hero_btn_explorar"), btn_w2, btn_h, False, True, modo, int(11 * escala)))
        canvas._btn_photos.extend([ph_b1_n, ph_b1_h, ph_b2_n, ph_b2_h])

        item_b1 = canvas.create_image(0, 0, anchor="nw", image=ph_b1_n)
        item_b2 = canvas.create_image(0, 0, anchor="nw", image=ph_b2_n)

        def _bind_canvas_btn(item_id, img_n, img_h, callback):
            canvas.tag_bind(item_id, "<Enter>", lambda _e: (canvas.itemconfigure(item_id, image=img_h), canvas.configure(cursor="hand2")))
            canvas.tag_bind(item_id, "<Leave>", lambda _e: (canvas.itemconfigure(item_id, image=img_n), canvas.configure(cursor="")))
            canvas.tag_bind(item_id, "<Button-1>", lambda _e: callback())

        _bind_canvas_btn(item_b1, ph_b1_n, ph_b1_h, self.mostrar_roteiro)
        _bind_canvas_btn(item_b2, ph_b2_n, ph_b2_h, self.mostrar_explorar)

        # 4. Título "O que você quer fazer?"
        item_cats_tit = canvas.create_text(0, 0, text=t("inicio_cats_titulo"), font=f_sub_h, fill=cor_tit1, anchor="center")

        # 5. Grid 3x2 de Cards Cinema / Apple TV (dinâmicos conforme viewport)
        card_items = []
        card_meta = []
        for i, card_info in enumerate(HOME_CATEGORIAS_CARDS):
            titulo_chave = card_info.get("titulo_i18n") or card_info.get("titulo_pt", "")
            titulo_txt = traduzir_categoria(titulo_chave)
            desc_txt = traduzir_categoria_desc(titulo_chave)
            if not desc_txt or desc_txt == titulo_chave:
                desc_txt = card_info.get("desc_pt", "")

            cor_tag_hex = (
                card_info["cor_tag_texto"][1]
                if isinstance(card_info["cor_tag_texto"], tuple)
                else card_info["cor_tag_texto"]
            )
            cor_borda_hover_hex = (
                card_info["cor_hover_borda"][1]
                if isinstance(card_info["cor_hover_borda"], tuple)
                else card_info["cor_hover_borda"]
            )
            item_c = canvas.create_image(0, 0, anchor="nw")
            card_items.append((i // 3, i % 3, item_c))
            card_meta.append({
                "item": item_c,
                "slug": card_info["slug"],
                "titulo": titulo_txt,
                "desc": desc_txt,
                "tags": tuple(card_info["tags"]),
                "cor_tag": cor_tag_hex,
                "cor_hover": cor_borda_hover_hex,
                "cat_filtro": card_info["filtro_categoria"],
                "txt_filtro": card_info.get("filtro_texto", ""),
            })

        def _renderizar_cards_cinema(cw_target: int, ch_target: int):
            novos_photos = []
            for meta in card_meta:
                pil_n = obter_pil_card_cinema_categoria(
                    slug=meta["slug"],
                    titulo=meta["titulo"],
                    descricao=meta["desc"],
                    tags=meta["tags"],
                    cor_tag_texto=meta["cor_tag"],
                    cor_borda_hover=meta["cor_hover"],
                    largura=cw_target,
                    altura=ch_target,
                    hover=False,
                )
                pil_h = obter_pil_card_cinema_categoria(
                    slug=meta["slug"],
                    titulo=meta["titulo"],
                    descricao=meta["desc"],
                    tags=meta["tags"],
                    cor_tag_texto=meta["cor_tag"],
                    cor_borda_hover=meta["cor_hover"],
                    largura=cw_target,
                    altura=ch_target,
                    hover=True,
                )
                ph_n = ImageTk.PhotoImage(pil_n)
                ph_h = ImageTk.PhotoImage(pil_h)
                novos_photos.extend([ph_n, ph_h])

                item_c = meta["item"]
                canvas.itemconfigure(item_c, image=ph_n)
                _bind_canvas_btn(
                    item_c,
                    ph_n,
                    ph_h,
                    lambda cf=meta["cat_filtro"], tf=meta["txt_filtro"]: self._abrir_categoria_home(cf, tf),
                )
            canvas._card_photos = novos_photos
            canvas._card_size = (cw_target, ch_target)

        _renderizar_cards_cinema(cw_init, ch_init)

        def _posicionar_elementos(w_vis: int, h_vis: int):
            w_vis = max(640, w_vis)
            h_vis = max(460, h_vis)
            cx = w_vis // 2
            cw_cur, ch_cur = canvas._card_size

            grid_h = 2 * ch_cur + gap_y
            total_h = hero_block_h + grid_h

            canvas._max_scroll = max(0, total_h + int(22 * escala) - h_vis)
            canvas._scroll_y = max(0, min(canvas._scroll_y, canvas._max_scroll))

            top_y = max(int(10 * escala), (h_vis - total_h) // 2) - canvas._scroll_y

            # Título Hero centralizado
            y_tit = top_y + h_hero_tit // 2
            x_tit_start = cx - (w_t1 + w_t2) // 2
            canvas.coords(item_t1, x_tit_start, y_tit)
            canvas.coords(item_t2, x_tit_start + w_t1, y_tit)

            # Botões Hero centralizados
            y_btn = top_y + h_hero_tit + h_gap_tit_btn
            total_bw = btn_w1 + btn_gap + btn_w2
            x_b1 = cx - total_bw // 2
            canvas.coords(item_b1, x_b1, y_btn)
            canvas.coords(item_b2, x_b1 + btn_w1 + btn_gap, y_btn)

            # Subtítulo de categorias
            y_sec = y_btn + btn_h + h_gap_btn_sec + h_sec_tit // 2
            canvas.coords(item_cats_tit, cx, y_sec)

            # Grid 3x2 amplo ocupando a área útil
            y_grid = top_y + hero_block_h
            grid_w = 3 * cw_cur + 2 * gap_x
            x_grid = cx - grid_w // 2
            for row_idx, col_idx, item_c in card_items:
                px = x_grid + col_idx * (cw_cur + gap_x)
                py = y_grid + row_idx * (ch_cur + gap_y)
                canvas.coords(item_c, px, py)

        def _atualizar_viewport(w_vis: int, h_vis: int):
            w_vis = max(320, w_vis)
            h_vis = max(240, h_vis)
            if canvas._bg_size != (w_vis, h_vis):
                novo_bg = obter_fundo_degrade_inicio(w_vis, h_vis, modo=modo)
                canvas._bg_photo = ImageTk.PhotoImage(novo_bg)
                canvas._bg_size = (w_vis, h_vis)
                canvas.itemconfigure(bg_item, image=canvas._bg_photo)

            cw_novo, ch_novo = _calcular_dimensoes_cards(w_vis, h_vis)
            cw_ant, ch_ant = canvas._card_size
            if abs(cw_novo - cw_ant) >= 6 or abs(ch_novo - ch_ant) >= 6:
                _renderizar_cards_cinema(cw_novo, ch_novo)
            _posicionar_elementos(w_vis, h_vis)

        def _ao_redimensionar(event):
            w_vis, h_vis = event.width, event.height
            _posicionar_elementos(w_vis, h_vis)
            if canvas._resize_job is not None:
                canvas.after_cancel(canvas._resize_job)
            canvas._resize_job = canvas.after(60, lambda w=w_vis, h=h_vis: _atualizar_viewport(w, h))

        def _ao_rolar(event):
            if canvas._max_scroll <= 0:
                return
            delta = -1 if event.delta > 0 else 1
            canvas._scroll_y = max(0, min(canvas._max_scroll, canvas._scroll_y + delta * 36))
            _posicionar_elementos(canvas.winfo_width(), canvas.winfo_height())

        canvas.bind("<Configure>", _ao_redimensionar)
        canvas.bind("<MouseWheel>", _ao_rolar)
        _posicionar_elementos(win_w, win_h)

    def _abrir_categoria_home(self, categoria: str, termo_busca: str = ""):
        """Abre a tela Explorar filtrada pela categoria (e termo opcional) do card inicial."""
        self.f_categoria = categoria
        self.f_texto = termo_busca
        self.mostrar_explorar()

    def _criar_card_destaque(self, master, local: Dict[str, Any], coluna: int):
        meta = METADADOS_LOCAIS.get(local.get("id", ""), {})
        loc_t = traduzir_local(local, meta)

        card = ctk.CTkFrame(master, fg_color=PANEL, corner_radius=12, border_width=1, border_color=LINE, cursor="hand2")
        card.grid(row=0, column=coluna, padx=6, sticky="nsew")

        img_ctk = obter_imagem_processada(local.get("id", ""), 360, 202, raio=12, apenas_topo=True)
        lbl_img = ctk.CTkLabel(card, text="", image=img_ctk)
        lbl_img.pack(side="top", fill="x", padx=0, pady=0)

        corpo = ctk.CTkFrame(card, fg_color="transparent")
        corpo.pack(side="top", fill="both", expand=True, padx=18, pady=16)

        meta_row = ctk.CTkFrame(corpo, fg_color="transparent")
        meta_row.pack(fill="x", pady=(0, 8))

        tag_cat = ctk.CTkFrame(meta_row, fg_color=TAG_BG, corner_radius=6, border_width=1, border_color=TAG_BORDER)
        tag_cat.pack(side="left")
        tag_txt = traduzir_categoria(local.get("categoria", ["Passeio"])[0])
        ctk.CTkLabel(
            tag_cat,
            text=tag_txt,
            font=fonte(10, "bold"),
            text_color=TAG_TEXT,
            padx=8,
            pady=2,
        ).pack()

        ctk.CTkLabel(
            meta_row,
            text=f"★ {meta.get('rating', 4.8)}",
            font=fonte(12, "bold"),
            text_color=AMBER,
        ).pack(side="right")

        ctk.CTkLabel(corpo, text=local["nome"], font=fonte(16, "bold"), text_color=TEXT_TITLE).pack(anchor="w", pady=(0, 4))

        preco = rotulo_preco(local.get("preco"))
        ctk.CTkLabel(
            corpo,
            text=preco,
            font=fonte(12, "bold"),
            text_color=TEXT_BRAND,
        ).pack(anchor="w", pady=(0, 14))

        botoes = ctk.CTkFrame(corpo, fg_color="transparent")
        botoes.pack(side="bottom", fill="x")

        presente = self._no_roteiro(local)
        btn_it = self._criar_botao_degrade(
            botoes,
            t("btn_no_roteiro") if presente else t("btn_add_roteiro"),
            150,
            36,
            estilo="success" if presente else "primary",
            raio=8,
        )
        btn_it.configure(command=lambda l=local, b=btn_it: self.alternar_roteiro_btn(l, b, estilo="card"))
        btn_it.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self._criar_botao_degrade(
            botoes,
            t("btn_detalhes"),
            94,
            36,
            estilo="glass",
            raio=8,
            command=lambda l=local: self.mostrar_detalhes(l, voltar=self.mostrar_inicio),
        ).pack(side="right")

        for w in (card, lbl_img, corpo):
            w.bind("<Button-1>", lambda _e, l=local: self.mostrar_detalhes(l, voltar=self.mostrar_inicio))

    def _filtrar_por_categoria(self, categoria: str):
        self.f_categoria = categoria
        self.mostrar_explorar()

    # ==================================================================
    # 3. Tela Explorar (Degradê Home + Glassmorphism RGBA sem "Sobras")
    # ==================================================================
    def mostrar_explorar(self):
        self._limpar_conteudo()
        self._marcar_aba_ativa("explorar")

        modo = "light" if ctk.get_appearance_mode().lower() == "light" else "dark"
        bg_fallback = "#F8FAFC" if modo == "light" else "#060b14"
        bg_glass_inner = "#FFFFFF" if modo == "light" else "#131b2d"

        tela_explorar = ctk.CTkFrame(self.conteudo, fg_color=bg_fallback, corner_radius=0)
        tela_explorar.pack(fill="both", expand=True)

        canvas = tk.Canvas(tela_explorar, highlightthickness=0, bd=0, bg=bg_fallback)
        scrollbar = ctk.CTkScrollbar(tela_explorar, orientation="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        try:
            escala = max(1.0, float(self._get_window_scaling()))
        except Exception:
            escala = 1.0

        win_w = max(960, self.winfo_width() or int(1280 * escala))
        win_h = max(580, (self.winfo_height() - int(102 * escala)) or int(700 * escala))

        canvas._bg_photo = None
        canvas._bg_size = (0, 0)
        canvas._filtros_bg_photo = None
        canvas._filtros_bg_size = (0, 0)
        canvas._bg_resize_job = None
        canvas._card_canvas_items = []
        canvas._card_photos = []
        canvas._empty_win_id = None
        canvas._empty_widget = None
        canvas._cards_w = 0
        canvas._escala = escala
        canvas._modo = modo

        bg_pil = obter_fundo_degrade_inicio(win_w, win_h, modo=modo)
        canvas._bg_photo = ImageTk.PhotoImage(bg_pil)
        canvas._bg_size = (win_w, win_h)
        bg_item = canvas.create_image(0, 0, anchor="nw", image=canvas._bg_photo)
        canvas._bg_item = bg_item

        def _sync_bg_y(*_args):
            canvas.coords(bg_item, 0, canvas.canvasy(0))
            canvas.tag_lower(bg_item)

        def _on_yscroll(*args):
            scrollbar.set(*args)
            _sync_bg_y()

        canvas.configure(yscrollcommand=_on_yscroll)

        # Título limpo diretamente sobre o degradê (sem eyebrow nem subtítulo)
        f_tit_exp = tkfont.Font(family=FONT_TITULO, size=-int(26 * escala), weight="bold")
        cor_tit_exp = "#0F172A" if modo == "light" else "#FFFFFF"
        item_tit_exp = canvas.create_text(0, 0, text=t("explorar_titulo"), font=f_tit_exp, fill=cor_tit_exp, anchor="nw")

        # Painel Flutuante de Filtros com fundo Glassmorphism RGBA (cantos 100% transparentes)
        item_filtros_bg = canvas.create_image(0, 0, anchor="nw")
        painel_filtros = ctk.CTkFrame(
            canvas,
            fg_color=bg_glass_inner,
            bg_color=bg_glass_inner,
            corner_radius=0,
            border_width=0,
        )

        # Linha 1: Busca rápida
        barra_busca = ctk.CTkFrame(
            painel_filtros,
            fg_color=("#F1F5F9", "#0e1525"),
            corner_radius=12,
            border_width=1,
            border_color=LINE,
        )
        barra_busca.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(barra_busca, text="🔍", font=fonte(15), text_color=TEXT_EXPLORAR).pack(side="left", padx=(14, 6), pady=7)

        self.entry_busca = ctk.CTkEntry(
            barra_busca,
            height=36,
            corner_radius=0,
            fg_color="transparent",
            border_width=0,
            text_color=TEXT_EXPLORAR,
            placeholder_text=t("explorar_busca_placeholder"),
            placeholder_text_color=TEXT_LIGHT,
            font=fonte(13),
        )
        self.entry_busca.pack(side="left", fill="x", expand=True)
        if self.f_texto:
            self.entry_busca.insert(0, self.f_texto)

        btn_limpar_busca = self._criar_botao_degrade(
            barra_busca,
            "✕",
            30,
            30,
            estilo="glass",
            raio=8,
            command=self._limpar_campo_busca,
        )
        btn_limpar_busca.pack(side="right", padx=(6, 10))

        # Linha 2: Chips de Categorias em degradê
        chips_frame = ctk.CTkFrame(painel_filtros, fg_color="transparent")
        chips_frame.pack(fill="x", pady=(0, 10))

        self.chips_botoes: Dict[str, ctk.CTkButton] = {}
        for chave_c in ["Todas", *CATEGORIAS_INFO.keys()]:
            ativo = chave_c == self.f_categoria
            txt_c = traduzir_categoria(chave_c)
            larg_c = max(96, int(len(txt_c) * 8.5 + 32))
            btn_c = self._criar_botao_degrade(
                chips_frame,
                txt_c,
                larg_c,
                32,
                estilo="primary" if ativo else "glass",
                raio=10,
                command=lambda n=chave_c: self._selecionar_categoria_chip(n),
            )
            btn_c.pack(side="left", padx=(0, 8))
            self.chips_botoes[chave_c] = btn_c

        # Linha 3: Preço em degradê, Bairro e Contagem
        bf_inner = ctk.CTkFrame(painel_filtros, fg_color="transparent")
        bf_inner.pack(fill="x")

        ctk.CTkLabel(bf_inner, text=t("explorar_preco_label"), font=fonte(12, "bold"), text_color=TEXT_EXPLORAR).pack(
            side="left", padx=(0, 8)
        )
        self.preco_botoes: Dict[str, ctk.CTkButton] = {}
        preco_wrap = ctk.CTkFrame(bf_inner, fg_color="transparent")
        preco_wrap.pack(side="left", padx=(0, 14))
        for chave_p in ("Qualquer", "Baixo", "Médio", "Alto"):
            rotulo_p = traduzir_preco_filtro(chave_p)
            ativo_p = self.f_preco == chave_p
            larg_p = max(72, int(len(rotulo_p) * 8.0 + 26))
            btn_p = self._criar_botao_degrade(
                preco_wrap,
                rotulo_p,
                larg_p,
                28,
                estilo="primary" if ativo_p else "glass",
                raio=8,
                command=lambda r=rotulo_p: self._filtrar_preco(r),
            )
            btn_p.pack(side="left", padx=(0, 6))
            self.preco_botoes[chave_p] = btn_p

        todos_bairros_label = t("filtro_todos_bairros")
        self._bairros_mapa_display = {
            todos_bairros_label: "Todos",
            "Cidade Velha": "Cidade Velha",
            "Campina": "Campina",
            "Nazaré": "Nazaré",
            "Umarizal": "Umarizal",
            "Região insular": "Região insular",
        }
        bairros_exibidos = list(self._bairros_mapa_display.keys())
        self.menu_bairro = ctk.CTkOptionMenu(
            bf_inner,
            values=bairros_exibidos,
            height=30,
            corner_radius=10,
            fg_color=("#F1F5F9", "#192338"),
            button_color=CARD_GLASS_HOVER,
            button_hover_color=LINE,
            text_color=TEXT_EXPLORAR,
            font=fonte(12),
            command=self._filtrar_bairro,
        )
        display_bairro_atual = todos_bairros_label if self.f_bairro == "Todos" else self.f_bairro
        self.menu_bairro.set(display_bairro_atual)
        self.menu_bairro.pack(side="left")

        self.lbl_contagem = ctk.CTkLabel(bf_inner, text="", font=fonte(12, "bold"), text_color=ACCENT_CYAN)
        self.lbl_contagem.pack(side="right")

        win_filtros = canvas.create_window(0, 0, anchor="nw", window=painel_filtros)

        def _on_mousewheel(event):
            if self.aba_atual == "explorar" and canvas.winfo_exists():
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
                _sync_bg_y()

        canvas.bind("<MouseWheel>", _on_mousewheel)
        canvas._mw_id = self.bind_all("<MouseWheel>", _on_mousewheel, add="+")

        self._explorar_canvas = canvas

        def _reposicionar_explorar(w_vis: int, recriar_se_mudar: bool = True):
            w_vis = max(720, int(w_vis))
            pad_x = int(32 * escala)
            content_w = w_vis - pad_x * 2
            gap_x = int(16 * escala)
            gap_y = int(16 * escala)

            y_cur = int(22 * escala)
            canvas.coords(item_tit_exp, pad_x, y_cur)
            y_cur += int(58 * escala)

            inset_x = int(14 * escala)
            inset_y = int(12 * escala)
            painel_filtros.update_idletasks()
            inner_h = max(int(122 * escala), painel_filtros.winfo_reqheight())
            filtros_h = inner_h + inset_y * 2

            if canvas._filtros_bg_size != (content_w, filtros_h):
                fg_bg = obter_pil_painel_glass(content_w, filtros_h, raio=16, modo=modo)
                canvas._filtros_bg_photo = ImageTk.PhotoImage(fg_bg)
                canvas._filtros_bg_size = (content_w, filtros_h)
                canvas.itemconfigure(item_filtros_bg, image=canvas._filtros_bg_photo)

            canvas.coords(item_filtros_bg, pad_x, y_cur)
            canvas.coords(win_filtros, pad_x + inset_x, y_cur + inset_y)
            canvas.itemconfigure(win_filtros, width=max(400, content_w - inset_x * 2))

            y_cards = y_cur + filtros_h + int(22 * escala)
            cw_phys = max(240, (content_w - 2 * gap_x) // 3)
            if recriar_se_mudar and abs(cw_phys - canvas._cards_w) >= 12:
                canvas._cards_w = cw_phys
                self._renderizar_catalogo()
                return

            ch_phys = max(int(310 * escala), int(cw_phys * 0.88))
            btn_h = int(34 * escala)
            btn_pad = int(14 * escala)
            btn_gap = int(8 * escala)
            btn_det_w = int(88 * escala)
            btn_rot_w = max(110, cw_phys - btn_pad * 2 - btn_gap - btn_det_w)

            max_bottom = y_cards + int(24 * escala)
            if canvas._empty_win_id is not None:
                canvas.coords(canvas._empty_win_id, pad_x, y_cards)
                canvas.itemconfigure(canvas._empty_win_id, width=content_w)
                max_bottom = max(max_bottom, y_cards + int(280 * escala))
            else:
                for idx, item_info in enumerate(canvas._card_canvas_items):
                    row = idx // 3
                    col = idx % 3
                    cx_pos = pad_x + col * (cw_phys + gap_x)
                    cy_pos = y_cards + row * (ch_phys + gap_y)
                    canvas.coords(item_info["bg"], cx_pos, cy_pos)
                    by = cy_pos + ch_phys - btn_pad - btn_h
                    canvas.coords(item_info["btn_rot"], cx_pos + btn_pad, by)
                    canvas.coords(item_info["btn_det"], cx_pos + btn_pad + btn_rot_w + btn_gap, by)
                    max_bottom = max(max_bottom, cy_pos + ch_phys + int(28 * escala))

            canvas.configure(scrollregion=(0, 0, w_vis, max(win_h, max_bottom)))
            _sync_bg_y()

        def _atualizar_bg_explorar(w_vis: int, h_vis: int):
            w_vis = max(320, int(w_vis))
            h_vis = max(240, int(h_vis))
            if canvas._bg_size != (w_vis, h_vis):
                novo_bg = obter_fundo_degrade_inicio(w_vis, h_vis, modo=modo)
                canvas._bg_photo = ImageTk.PhotoImage(novo_bg)
                canvas._bg_size = (w_vis, h_vis)
                canvas.itemconfigure(bg_item, image=canvas._bg_photo)
            _reposicionar_explorar(w_vis)

        def _ao_redim_explorar(event):
            _reposicionar_explorar(event.width)
            if canvas._bg_resize_job is not None:
                canvas.after_cancel(canvas._bg_resize_job)
            canvas._bg_resize_job = canvas.after(
                60, lambda w=event.width, h=event.height: _atualizar_bg_explorar(w, h)
            )

        canvas._reposicionar = _reposicionar_explorar
        canvas.bind("<Configure>", _ao_redim_explorar)

        self.entry_busca.bind("<KeyRelease>", lambda _e: self._renderizar_catalogo())
        self._renderizar_catalogo()

    def _limpar_campo_busca(self):
        self.entry_busca.delete(0, "end")
        self.f_texto = ""
        self._renderizar_catalogo()

    def _selecionar_categoria_chip(self, nome_c: str):
        self.f_categoria = nome_c
        for n, btn in self.chips_botoes.items():
            ativo = n == nome_c
            self._atualizar_botao_degrade(btn, estilo="primary" if ativo else "glass")
        self._renderizar_catalogo()

    def _filtrar_preco(self, rotulo: str):
        self.f_preco = chave_preco_por_rotulo(rotulo)
        for chave_p, btn in getattr(self, "preco_botoes", {}).items():
            ativo_p = chave_p == self.f_preco
            self._atualizar_botao_degrade(btn, estilo="primary" if ativo_p else "glass")
        self._renderizar_catalogo()

    def _filtrar_bairro(self, valor_exibido: str):
        self.f_bairro = self._bairros_mapa_display.get(valor_exibido, valor_exibido)
        self._renderizar_catalogo()

    def _alternar_roteiro_explorar_canvas(self, canvas: tk.Canvas, local: Dict[str, Any], info_item: Dict[str, Any]):
        """Alterna o local no roteiro e atualiza imediatamente o botão RGBA no Canvas."""
        if self._no_roteiro(local):
            self.roteiro = remover(self.roteiro, local.get("id", ""), usuario_id=self.usuario_id)
            self._toast(t("toast_rem_roteiro", nome=local["nome"]))
            presente = False
        else:
            self.roteiro = adicionar(self.roteiro, local, usuario_id=self.usuario_id)
            self._toast(t("toast_add_roteiro", nome=local["nome"]), cor_bg=TERTIARY_CONTAINER)
            presente = True

        ph_n = info_item["ph_rot_ok_n"] if presente else info_item["ph_rot_add_n"]
        ph_h = info_item["ph_rot_ok_h"] if presente else info_item["ph_rot_add_h"]
        info_item["cur_rot_n"] = ph_n
        info_item["cur_rot_h"] = ph_h
        canvas.itemconfigure(info_item["btn_rot"], image=ph_h)
        if hasattr(self, "btn_salvos_pill"):
            self.btn_salvos_pill.configure(text=t("btn_salvos_nav", n=len(self.roteiro)))
        self._invalidar_cache_telas()

    def _renderizar_catalogo(self):
        canvas = getattr(self, "_explorar_canvas", None)
        if canvas is None or not canvas.winfo_exists():
            return

        for info in canvas._card_canvas_items:
            canvas.delete(info["bg"])
            canvas.delete(info["btn_rot"])
            canvas.delete(info["btn_det"])
        if canvas._empty_win_id is not None:
            canvas.delete(canvas._empty_win_id)
            canvas._empty_win_id = None
        if canvas._empty_widget is not None and canvas._empty_widget.winfo_exists():
            canvas._empty_widget.destroy()
            canvas._empty_widget = None
        canvas._card_canvas_items.clear()
        canvas._card_photos.clear()

        self.f_texto = self.entry_busca.get().strip()
        encontrados = buscar_locais(self.locais, self.f_texto, self.f_categoria, self.f_preco)

        if self.f_bairro != "Todos":
            encontrados = [l for l in encontrados if l.get("bairro", "").casefold() == self.f_bairro.casefold()]

        self.lbl_contagem.configure(text=t("explorar_contagem", n=len(encontrados), total=len(self.locais)))

        escala = canvas._escala
        modo = canvas._modo
        w_vis = max(960, canvas.winfo_width() or self.winfo_width() or int(1280 * escala))
        pad_x = int(32 * escala)
        gap_x = int(16 * escala)
        cw_phys = max(240, (w_vis - pad_x * 2 - 2 * gap_x) // 3)
        ch_phys = max(int(310 * escala), int(cw_phys * 0.88))
        canvas._cards_w = cw_phys

        if not encontrados:
            vazio = ctk.CTkFrame(
                canvas,
                fg_color=CARD_GLASS,
                corner_radius=16,
                border_width=1,
                border_color=LINE,
                width=max(560, int((w_vis - pad_x * 2) / escala)),
            )
            self._criar_estado_vazio(vazio)
            canvas._empty_widget = vazio
            canvas._empty_win_id = canvas.create_window(pad_x, 0, anchor="nw", window=vazio)
            canvas._reposicionar(w_vis, recriar_se_mudar=False)
            return

        btn_h = int(34 * escala)
        btn_pad = int(14 * escala)
        btn_gap = int(8 * escala)
        btn_det_w = int(88 * escala)
        btn_rot_w = max(110, cw_phys - btn_pad * 2 - btn_gap - btn_det_w)
        r_btn = int(10 * escala)

        ph_rot_add_n = ImageTk.PhotoImage(obter_pil_botao_acao(t("btn_add_roteiro"), btn_rot_w, btn_h, "primary", False, modo, r_btn))
        ph_rot_add_h = ImageTk.PhotoImage(obter_pil_botao_acao(t("btn_add_roteiro"), btn_rot_w, btn_h, "primary", True, modo, r_btn))
        ph_rot_ok_n = ImageTk.PhotoImage(obter_pil_botao_acao(t("btn_no_roteiro"), btn_rot_w, btn_h, "success", False, modo, r_btn))
        ph_rot_ok_h = ImageTk.PhotoImage(obter_pil_botao_acao(t("btn_no_roteiro"), btn_rot_w, btn_h, "success", True, modo, r_btn))
        ph_det_n = ImageTk.PhotoImage(obter_pil_botao_acao(t("btn_detalhes"), btn_det_w, btn_h, "glass", False, modo, r_btn))
        ph_det_h = ImageTk.PhotoImage(obter_pil_botao_acao(t("btn_detalhes"), btn_det_w, btn_h, "glass", True, modo, r_btn))
        canvas._card_photos.extend([ph_rot_add_n, ph_rot_add_h, ph_rot_ok_n, ph_rot_ok_h, ph_det_n, ph_det_h])

        for local in encontrados:
            meta = METADADOS_LOCAIS.get(local.get("id", ""), {})
            cat_txt = traduzir_categoria(local.get("categoria", ["Passeio"])[0])
            rating = float(meta.get("rating", 4.8))
            preco_bairro = f"{rotulo_preco(local.get('preco'))}  •  {local.get('bairro', 'Belém')}"

            pil_n = obter_pil_card_explorar(local.get("id", ""), local["nome"], cat_txt, rating, preco_bairro, cw_phys, ch_phys, False, modo)
            pil_h = obter_pil_card_explorar(local.get("id", ""), local["nome"], cat_txt, rating, preco_bairro, cw_phys, ch_phys, True, modo)
            ph_bg_n = ImageTk.PhotoImage(pil_n)
            ph_bg_h = ImageTk.PhotoImage(pil_h)
            canvas._card_photos.extend([ph_bg_n, ph_bg_h])

            presente = self._no_roteiro(local)
            cur_rot_n = ph_rot_ok_n if presente else ph_rot_add_n
            cur_rot_h = ph_rot_ok_h if presente else ph_rot_add_h

            item_bg = canvas.create_image(0, 0, anchor="nw", image=ph_bg_n)
            item_rot = canvas.create_image(0, 0, anchor="nw", image=cur_rot_n)
            item_det = canvas.create_image(0, 0, anchor="nw", image=ph_det_n)

            info_item = {
                "bg": item_bg,
                "btn_rot": item_rot,
                "btn_det": item_det,
                "ph_bg_n": ph_bg_n,
                "ph_bg_h": ph_bg_h,
                "ph_rot_add_n": ph_rot_add_n,
                "ph_rot_add_h": ph_rot_add_h,
                "ph_rot_ok_n": ph_rot_ok_n,
                "ph_rot_ok_h": ph_rot_ok_h,
                "cur_rot_n": cur_rot_n,
                "cur_rot_h": cur_rot_h,
            }
            canvas._card_canvas_items.append(info_item)

            canvas.tag_bind(item_bg, "<Enter>", lambda _e, ii=info_item: (canvas.itemconfigure(ii["bg"], image=ii["ph_bg_h"]), canvas.configure(cursor="hand2")))
            canvas.tag_bind(item_bg, "<Leave>", lambda _e, ii=info_item: (canvas.itemconfigure(ii["bg"], image=ii["ph_bg_n"]), canvas.configure(cursor="")))
            canvas.tag_bind(item_bg, "<Button-1>", lambda _e, l=local: self.mostrar_detalhes(l, voltar=self.mostrar_explorar))

            canvas.tag_bind(item_rot, "<Enter>", lambda _e, ii=info_item: (canvas.itemconfigure(ii["bg"], image=ii["ph_bg_h"]), canvas.itemconfigure(ii["btn_rot"], image=ii["cur_rot_h"]), canvas.configure(cursor="hand2")))
            canvas.tag_bind(item_rot, "<Leave>", lambda _e, ii=info_item: (canvas.itemconfigure(ii["btn_rot"], image=ii["cur_rot_n"]), canvas.configure(cursor="")))
            canvas.tag_bind(item_rot, "<Button-1>", lambda _e, l=local, ii=info_item: self._alternar_roteiro_explorar_canvas(canvas, l, ii))

            canvas.tag_bind(item_det, "<Enter>", lambda _e, ii=info_item, ih=ph_det_h: (canvas.itemconfigure(ii["bg"], image=ii["ph_bg_h"]), canvas.itemconfigure(ii["btn_det"], image=ih), canvas.configure(cursor="hand2")))
            canvas.tag_bind(item_det, "<Leave>", lambda _e, ii=info_item, in_=ph_det_n: (canvas.itemconfigure(ii["btn_det"], image=in_), canvas.configure(cursor="")))
            canvas.tag_bind(item_det, "<Button-1>", lambda _e, l=local: self.mostrar_detalhes(l, voltar=self.mostrar_explorar))

        canvas._reposicionar(w_vis, recriar_se_mudar=False)

    def _criar_estado_vazio(self, master):
        vazio = ctk.CTkFrame(master, fg_color="transparent")
        vazio.pack(pady=60)
        ctk.CTkLabel(vazio, text="🔎", font=fonte(42), text_color=TEXT_EXPLORAR).pack(pady=(0, 6))
        ctk.CTkLabel(vazio, text=t("vazio_titulo"), font=fonte_titulo(18, "bold"), text_color=TEXT_EXPLORAR).pack(pady=(0, 4))
        ctk.CTkLabel(
            vazio,
            text=t("vazio_subtitulo"),
            font=fonte(13),
            text_color=TEXT_EXPLORAR,
        ).pack()
        self._criar_botao_degrade(
            vazio,
            t("vazio_btn_limpar"),
            180,
            38,
            estilo="primary",
            raio=10,
            command=self._resetar_filtros,
        ).pack(pady=(16, 0))

    def _resetar_filtros(self):
        self.entry_busca.delete(0, "end")
        self.f_texto = ""
        self.f_categoria = "Todas"
        self.f_preco = "Qualquer"
        self.f_bairro = "Todos"
        for chave_p, btn in getattr(self, "preco_botoes", {}).items():
            self._atualizar_botao_degrade(btn, estilo="primary" if chave_p == "Qualquer" else "glass")
        self.menu_bairro.set(t("filtro_todos_bairros"))
        self._selecionar_categoria_chip("Todas")

    # ==================================================================
    # 4. Tela Detalhes da Atração
    # ==================================================================
    def mostrar_detalhes(self, local: Dict[str, Any], voltar=None):
        voltar = voltar or self.mostrar_explorar
        self._local_detalhe_atual = local
        self._voltar_detalhe_atual = voltar

        self._limpar_conteudo()
        self._marcar_aba_ativa("detalhes")
        meta = METADADOS_LOCAIS.get(local.get("id", ""), {})
        loc_t = traduzir_local(local, meta)

        rolagem = self._criar_rolagem_com_degrade()
        rolagem.pack(fill="both", expand=True)

        inner = ctk.CTkFrame(rolagem, fg_color="transparent")
        inner.pack(fill="x", padx=32, pady=(16, 40))

        # 1. Breadcrumb & Top Bar de Ações
        top_bar = ctk.CTkFrame(inner, fg_color="transparent")
        top_bar.pack(fill="x", pady=(0, 14))

        bc_frame = ctk.CTkFrame(top_bar, fg_color="transparent")
        bc_frame.pack(side="left")

        self._criar_botao_degrade(
            bc_frame,
            t("btn_voltar"),
            86,
            34,
            estilo="glass",
            raio=9,
            command=voltar,
        ).pack(side="left", padx=(0, 12))

        ctk.CTkLabel(
            bc_frame,
            text=f"{t('breadcrumb_inicio')}  /  {t('breadcrumb_explorar')}  /  {local.get('bairro', 'Belém')}  /  ",
            font=fonte(12),
            text_color=TEXT_MUTED,
        ).pack(side="left")
        ctk.CTkLabel(bc_frame, text=local["nome"], font=fonte(12, "bold"), text_color=TEXT_TITLE).pack(side="left")

        acoes_topo = ctk.CTkFrame(top_bar, fg_color="transparent")
        acoes_topo.pack(side="right")

        self._criar_botao_degrade(
            acoes_topo,
            t("btn_compartilhar"),
            124,
            34,
            estilo="glass",
            raio=9,
            command=lambda: self._toast(t("toast_compartilhar")),
        ).pack(side="left", padx=(0, 8))

        presente = self._no_roteiro(local)
        btn_fav = self._criar_botao_degrade(
            acoes_topo,
            t("btn_salvo_roteiro") if presente else t("btn_salvar_fav"),
            164,
            34,
            estilo="success" if presente else "glass",
            raio=9,
        )
        btn_fav.configure(command=lambda l=local, b=btn_fav: self.alternar_roteiro_btn(l, b, estilo="fav"))
        btn_fav.pack(side="left")

        # 2. Bento Visual Gallery
        galeria = ctk.CTkFrame(inner, fg_color="transparent")
        galeria.pack(fill="x", pady=(0, 18))
        galeria.grid_columnconfigure(0, weight=7, uniform="gal")
        galeria.grid_columnconfigure(1, weight=4, uniform="gal")

        img_principal = obter_imagem_processada(local.get("id", ""), 680, 360, raio=16, gradiente_base=True)
        lbl_p = ctk.CTkLabel(galeria, text="", image=img_principal)
        lbl_p.grid(row=0, column=0, padx=(0, 8), sticky="nsew")

        sec_box = ctk.CTkFrame(galeria, fg_color="transparent")
        sec_box.grid(row=0, column=1, sticky="nsew")

        id_sec_1 = "feliz-lusitania-2" if local.get("id") == "feliz-lusitania" else (
            "bistro-guajara-noturno" if local.get("id") == "estacao-das-docas" else "estacao-das-docas"
        )
        img_sec_1 = obter_imagem_processada(id_sec_1, 380, 172, raio=16)
        lbl_s1 = ctk.CTkLabel(sec_box, text="", image=img_sec_1)
        lbl_s1.pack(fill="x", pady=(0, 8))

        id_sec_2 = "feliz-lusitania-3" if local.get("id") == "feliz-lusitania" else "ver-o-peso"
        img_sec_2 = obter_imagem_processada(id_sec_2, 380, 172, raio=16)
        lbl_s2 = ctk.CTkLabel(sec_box, text="", image=img_sec_2)
        lbl_s2.pack(fill="x")

        # 3. Cabeçalho de Título e Tags
        cab_detalhes = ctk.CTkFrame(inner, fg_color="transparent")
        cab_detalhes.pack(fill="x", pady=(4, 16))

        tags_line = ctk.CTkFrame(cab_detalhes, fg_color="transparent")
        tags_line.pack(anchor="w", pady=(0, 6))

        tag1 = ctk.CTkFrame(tags_line, fg_color=TAG_BG, corner_radius=10, border_width=1, border_color=TAG_BORDER)
        tag1.pack(side="left", padx=(0, 6))
        ctk.CTkLabel(
            tag1,
            text=loc_t.get("destaque_tag") or "Belém",
            font=fonte(11, "bold"),
            text_color=TAG_TEXT,
            padx=10,
            pady=3,
        ).pack()

        tag2 = ctk.CTkFrame(tags_line, fg_color=CARD_GLASS, corner_radius=10, border_width=1, border_color=LINE)
        tag2.pack(side="left", padx=(0, 6))
        ctk.CTkLabel(
            tag2,
            text=f"★ {meta.get('rating', 4.9)} ({meta.get('avaliacoes', '1.8k')} {t('avaliacoes_suffix')})",
            font=fonte(11, "bold"),
            text_color=AMBER,
            padx=10,
            pady=3,
        ).pack()

        ctk.CTkLabel(cab_detalhes, text=local["nome"], font=fonte_titulo(28, "bold"), text_color=TEXT_TITLE).pack(anchor="w")
        ctk.CTkLabel(
            cab_detalhes,
            text=f"📍 {loc_t.get('endereco', local.get('endereco', 'Belém, Pará'))}",
            font=fonte(13),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", pady=(2, 6))

        # 4. Grid de Conteúdo Principal
        grid_conteudo = ctk.CTkFrame(inner, fg_color="transparent")
        grid_conteudo.pack(fill="x")
        grid_conteudo.grid_columnconfigure(0, weight=65, uniform="detalhes_cols")
        grid_conteudo.grid_columnconfigure(1, weight=35, uniform="detalhes_cols")

        # === COLUNA ESQUERDA ===
        col_esq = ctk.CTkFrame(grid_conteudo, fg_color="transparent")
        col_esq.grid(row=0, column=0, padx=(0, 16), sticky="nsew")

        bloco_sobre = ctk.CTkFrame(col_esq, fg_color=CARD_GLASS, corner_radius=16, border_width=1, border_color=LINE)
        bloco_sobre.pack(fill="x", pady=(0, 16))

        bs_inner = ctk.CTkFrame(bloco_sobre, fg_color="transparent")
        bs_inner.pack(fill="both", expand=True, padx=22, pady=18)

        ctk.CTkLabel(bs_inner, text=t("detalhes_sobre_titulo"), font=fonte_titulo(18, "bold"), text_color=TEXT_TITLE).pack(
            anchor="w", pady=(0, 8)
        )
        ctk.CTkLabel(
            bs_inner,
            text=loc_t.get("descricao", local["descricao"]),
            font=fonte(13),
            text_color=TEXT,
            justify="left",
            wraplength=640,
        ).pack(anchor="w", pady=(0, 8))

        ctk.CTkLabel(
            bs_inner,
            text=f"{t('detalhes_importancia')} {loc_t.get('por_que_visitar', local.get('por_que_visitar', ''))}",
            font=fonte(13),
            text_color=TEXT_MUTED,
            justify="left",
            wraplength=640,
        ).pack(anchor="w")

        ctk.CTkLabel(col_esq, text=t("detalhes_destaques_titulo"), font=fonte_titulo(18, "bold"), text_color=TEXT_TITLE).pack(
            anchor="w", pady=(6, 10)
        )

        grid_destaques_detalhe = ctk.CTkFrame(col_esq, fg_color="transparent")
        grid_destaques_detalhe.pack(fill="x", pady=(0, 16))
        grid_destaques_detalhe.grid_columnconfigure((0, 1), weight=1, uniform="pq_visitar")

        itens_pq = loc_t.get("destaques_cards", [])
        for i, (ic, tit, desc) in enumerate(itens_pq[:4]):
            c_pq = ctk.CTkFrame(grid_destaques_detalhe, fg_color=CARD_GLASS, corner_radius=16, border_width=1, border_color=LINE)
            c_pq.grid(row=i // 2, column=i % 2, padx=4, pady=4, sticky="nsew")

            cpq_inner = ctk.CTkFrame(c_pq, fg_color="transparent")
            cpq_inner.pack(fill="both", expand=True, padx=14, pady=12)

            topo_pq = ctk.CTkFrame(cpq_inner, fg_color="transparent")
            topo_pq.pack(fill="x")
            ctk.CTkLabel(topo_pq, text=ic, font=fonte(16)).pack(side="left", padx=(0, 6))
            ctk.CTkLabel(topo_pq, text=tit, font=fonte(13, "bold"), text_color=TEXT_TITLE).pack(side="left")

            ctk.CTkLabel(cpq_inner, text=desc, font=fonte(12), text_color=TEXT_MUTED, justify="left", wraplength=280).pack(
                anchor="w", pady=(4, 0)
            )

        # === COLUNA DIREITA ===
        col_dir = ctk.CTkFrame(grid_conteudo, fg_color="transparent")
        col_dir.grid(row=0, column=1, sticky="nsew")

        card_planejamento = ctk.CTkFrame(col_dir, fg_color=CARD_GLASS, corner_radius=16, border_width=1, border_color=LINE)
        card_planejamento.pack(fill="x", pady=(0, 16))

        cp_inner = ctk.CTkFrame(card_planejamento, fg_color="transparent")
        cp_inner.pack(fill="both", expand=True, padx=22, pady=20)

        cp_topo = ctk.CTkFrame(cp_inner, fg_color="transparent")
        cp_topo.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(cp_topo, text=t("detalhes_ingresso"), font=fonte(10, "bold"), text_color=TEXT_MUTED).pack(anchor="w")
        preco_val = loc_t.get("preco_tag", rotulo_preco(local.get("preco")))
        ctk.CTkLabel(cp_topo, text=preco_val, font=fonte_titulo(20, "bold"), text_color=TEXT_TITLE).pack(anchor="w")

        status_box = ctk.CTkFrame(cp_inner, fg_color=TERTIARY_FIXED, corner_radius=8)
        status_box.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(
            status_box,
            text=f"{t('detalhes_aberto_agora')}  •  {loc_t.get('horario', '09h às 18h')}",
            font=fonte(11, "bold"),
            text_color=ON_TERTIARY_FIXED,
            padx=12,
            pady=6,
            wraplength=290,
            justify="left",
        ).pack(anchor="w")

        clima_box = ctk.CTkFrame(cp_inner, fg_color=PANEL_SUBTLE, corner_radius=8, border_width=1, border_color=LINE)
        clima_box.pack(fill="x", pady=(0, 16))
        ctk.CTkLabel(
            clima_box,
            text=t("detalhes_clima"),
            font=fonte(11),
            text_color=TEXT_TITLE,
            padx=12,
            pady=8,
            wraplength=280,
            justify="left",
        ).pack(anchor="w")

        presente = self._no_roteiro(local)
        self.btn_acao_detalhe = self._criar_botao_degrade(
            cp_inner,
            t("detalhes_salvo_roteiro") if presente else t("detalhes_add_roteiro"),
            290,
            44,
            estilo="success" if presente else "primary",
            raio=10,
        )
        self.btn_acao_detalhe.configure(
            command=lambda l=local: self.alternar_roteiro_btn(l, self.btn_acao_detalhe, estilo="detalhe")
        )
        self.btn_acao_detalhe.pack(fill="x", pady=(0, 10))

        self._criar_botao_degrade(
            cp_inner,
            t("detalhes_maps"),
            290,
            38,
            estilo="glass",
            raio=10,
            command=lambda: webbrowser.open(f"https://maps.google.com/?q={local['nome']}+Belem"),
        ).pack(fill="x", pady=(0, 14))

        ctk.CTkFrame(cp_inner, height=1, fg_color=LINE).pack(fill="x", pady=(0, 12))

        praticas = [
            ("⏱️", t("detalhes_tempo_sugerido", duracao=loc_t.get("duracao", local.get("duracao", "1h30 a 2h")))),
            ("❄️", t("detalhes_clima_ar")),
            ("📷", t("detalhes_fotos")),
            ("♿", t("detalhes_acessibilidade")),
        ]
        for ic, txt in praticas:
            r = ctk.CTkFrame(cp_inner, fg_color="transparent")
            r.pack(fill="x", pady=2)
            ctk.CTkLabel(r, text=ic, font=fonte(12)).pack(side="left", padx=(0, 6))
            ctk.CTkLabel(r, text=txt, font=fonte(11), text_color=TEXT_MUTED).pack(side="left")

    # ==================================================================
    # 5. Tela Meu Roteiro (Degradê Home + Glassmorphism RGBA sem "Sobras")
    # ==================================================================
    def mostrar_roteiro(self):
        self._limpar_conteudo()
        self._marcar_aba_ativa("roteiro")

        modo = "light" if ctk.get_appearance_mode().lower() == "light" else "dark"
        bg_fallback = "#F8FAFC" if modo == "light" else "#060b14"
        bg_glass_inner = "#FFFFFF" if modo == "light" else "#131b2d"

        tela_rot = ctk.CTkFrame(self.conteudo, fg_color=bg_fallback, corner_radius=0)
        tela_rot.pack(fill="both", expand=True)

        canvas = tk.Canvas(tela_rot, highlightthickness=0, bd=0, bg=bg_fallback)
        scrollbar = ctk.CTkScrollbar(tela_rot, orientation="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        try:
            escala = max(1.0, float(self._get_window_scaling()))
        except Exception:
            escala = 1.0

        win_w = max(960, self.winfo_width() or int(1280 * escala))
        win_h = max(580, (self.winfo_height() - int(102 * escala)) or int(700 * escala))

        canvas._bg_photo = None
        canvas._bg_size = (0, 0)
        canvas._resize_job = None
        canvas._rot_photos = []
        canvas._layout_w = 0
        canvas._escala = escala
        canvas._modo = modo

        bg_pil = obter_fundo_degrade_inicio(win_w, win_h, modo=modo)
        canvas._bg_photo = ImageTk.PhotoImage(bg_pil)
        canvas._bg_size = (win_w, win_h)
        bg_item = canvas.create_image(0, 0, anchor="nw", image=canvas._bg_photo)

        def _sync_bg_y(*_args):
            canvas.coords(bg_item, 0, canvas.canvasy(0))
            canvas.tag_lower(bg_item)

        def _on_yscroll(*args):
            scrollbar.set(*args)
            _sync_bg_y()

        canvas.configure(yscrollcommand=_on_yscroll)

        def _on_mousewheel(event):
            if self.aba_atual == "roteiro" and canvas.winfo_exists():
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
                _sync_bg_y()

        canvas.bind("<MouseWheel>", _on_mousewheel)
        self.bind_all("<MouseWheel>", _on_mousewheel, add="+")

        # Fontes Tk proporcionais ao DPI
        f_tit_rot = tkfont.Font(family=FONT_TITULO, size=-int(26 * escala), weight="bold")
        f_kpi_lbl = tkfont.Font(family=FONT_CORPO, size=-int(10 * escala), weight="bold")
        f_kpi_val = tkfont.Font(family=FONT_TITULO, size=-int(18 * escala), weight="bold")
        f_turno = tkfont.Font(family=FONT_TITULO, size=-int(16 * escala), weight="bold")
        f_conn = tkfont.Font(family=FONT_CORPO, size=-int(11 * escala), weight="normal")
        f_alm_tag = tkfont.Font(family=FONT_CORPO, size=-int(10 * escala), weight="bold")
        f_alm_tit = tkfont.Font(family=FONT_TITULO, size=-int(14 * escala), weight="bold")
        f_alm_desc = tkfont.Font(family=FONT_CORPO, size=-int(12 * escala), weight="normal")
        f_num = tkfont.Font(family=FONT_CORPO, size=-int(13 * escala), weight="bold")
        f_side_tit = tkfont.Font(family=FONT_TITULO, size=-int(15 * escala), weight="bold")
        f_side_pill = tkfont.Font(family=FONT_CORPO, size=-int(10 * escala), weight="bold")
        f_side_seq = tkfont.Font(family=FONT_CORPO, size=-int(11 * escala), weight="bold")

        cor_tit = "#0F172A" if modo == "light" else "#FFFFFF"
        cor_muted = "#475569" if modo == "light" else "#CBD5E1"
        cor_cyan = "#0284C7" if modo == "light" else "#38bdf8"
        cor_amber = "#B45309" if modo == "light" else "#FBBF24"
        cor_rail = "#CBD5E1" if modo == "light" else "#263044"

        def _renderizar_roteiro_canvas(w_vis: int):
            w_vis = max(860, int(w_vis))
            canvas._layout_w = w_vis

            # Remove todos os itens dinâmicos mantendo apenas bg_item
            for item_id in canvas.find_all():
                if item_id != bg_item:
                    canvas.delete(item_id)
            for child in list(canvas.winfo_children()):
                child.destroy()
            canvas._rot_photos.clear()

            pad_x = int(28 * escala)
            content_w = w_vis - pad_x * 2
            y_cur = int(18 * escala)

            # --- A. Cabeçalho Limpo (sem eyebrow nem subtítulo) + 3 Botões RGBA ---
            item_tit = canvas.create_text(pad_x, y_cur + int(19 * escala), text=t("roteiro_titulo"), font=f_tit_rot, fill=cor_tit, anchor="w")

            bw_ia, bw_sav, bw_lim = int(156 * escala), int(96 * escala), int(86 * escala)
            bh_top = int(36 * escala)
            bgap = int(8 * escala)
            r_btn = int(10 * escala)

            def _make_btn(txt, bw, bh, estilo, cb, x_pos, y_pos, r=r_btn):
                ph_n = ImageTk.PhotoImage(obter_pil_botao_acao(txt, bw, bh, estilo, False, modo, r))
                ph_h = ImageTk.PhotoImage(obter_pil_botao_acao(txt, bw, bh, estilo, True, modo, r))
                canvas._rot_photos.extend([ph_n, ph_h])
                bid = canvas.create_image(x_pos, y_pos, anchor="nw", image=ph_n)
                canvas.tag_bind(bid, "<Enter>", lambda _e, i=bid, ih=ph_h: (canvas.itemconfigure(i, image=ih), canvas.configure(cursor="hand2")))
                canvas.tag_bind(bid, "<Leave>", lambda _e, i=bid, in_=ph_n: (canvas.itemconfigure(i, image=in_), canvas.configure(cursor="")))
                canvas.tag_bind(bid, "<Button-1>", lambda _e, fn=cb: fn())
                return bid

            x_lim = w_vis - pad_x - bw_lim
            x_sav = x_lim - bgap - bw_sav
            x_ia = x_sav - bgap - bw_ia
            _make_btn(t("btn_otimizar_ia"), bw_ia, bh_top, "primary", self._otimizar_roteiro_ia, x_ia, y_cur)
            _make_btn(t("btn_salvar"), bw_sav, bh_top, "glass", self._confirmar_salvamento_banco, x_sav, y_cur)
            _make_btn(t("btn_limpar"), bw_lim, bh_top, "danger", self._confirmar_limpar_roteiro, x_lim, y_cur)

            y_cur += int(52 * escala)

            # --- B. Três KPIs Horizontais em Glassmorphism ---
            total_paradas = len(self.roteiro)
            if total_paradas == 0:
                metricas = [
                    ("⏱️", t("kpi_duracao"), "0h", "#0C4A6E" if modo == "dark" else "#E0F2FE"),
                    ("📍", t("kpi_paradas"), t("kpi_paradas_zero"), "#1E1B4B" if modo == "dark" else "#E0E7FF"),
                    ("💰", t("kpi_gasto"), "R$ 0", "#064E3B" if modo == "dark" else "#D1FAE5"),
                ]
            else:
                metricas = [
                    ("⏱️", t("kpi_duracao"), t("kpi_duracao_val", h=total_paradas * 2), "#0C4A6E" if modo == "dark" else "#E0F2FE"),
                    ("📍", t("kpi_paradas"), t("kpi_paradas_val", n=total_paradas), "#1E1B4B" if modo == "dark" else "#E0E7FF"),
                    ("💰", t("kpi_gasto"), t("kpi_gasto_val", v=total_paradas * 15), "#064E3B" if modo == "dark" else "#D1FAE5"),
                ]

            kpi_gap = int(14 * escala)
            kpi_w = (content_w - 2 * kpi_gap) // 3
            kpi_h = int(66 * escala)
            for idx_k, (ic, tit_k, val_k, _bg_k) in enumerate(metricas):
                kx = pad_x + idx_k * (kpi_w + kpi_gap)
                w_k = (content_w - 2 * (kpi_w + kpi_gap)) if idx_k == 2 else kpi_w
                ph_kpi = ImageTk.PhotoImage(obter_pil_painel_glass(w_k, kpi_h, raio=14, modo=modo))
                canvas._rot_photos.append(ph_kpi)
                canvas.create_image(kx, y_cur, anchor="nw", image=ph_kpi)
                canvas.create_text(kx + int(22 * escala), y_cur + kpi_h // 2, text=ic, font=f_turno, fill=cor_tit, anchor="w")
                canvas.create_text(kx + int(56 * escala), y_cur + int(21 * escala), text=tit_k.upper(), font=f_kpi_lbl, fill=cor_muted, anchor="w")
                canvas.create_text(kx + int(56 * escala), y_cur + int(44 * escala), text=val_k, font=f_kpi_val, fill=cor_tit, anchor="w")

            y_cur += kpi_h + int(20 * escala)

            # Estado vazio
            if not self.roteiro:
                vazio_h = int(260 * escala)
                ph_vaz = ImageTk.PhotoImage(obter_pil_painel_glass(content_w, vazio_h, raio=16, modo=modo))
                canvas._rot_photos.append(ph_vaz)
                canvas.create_image(pad_x, y_cur, anchor="nw", image=ph_vaz)
                cx_v = pad_x + content_w // 2
                canvas.create_text(cx_v, y_cur + int(64 * escala), text="🗺️", font=f_tit_rot, fill=cor_tit)
                canvas.create_text(cx_v, y_cur + int(112 * escala), text=t("roteiro_vazio_titulo"), font=f_kpi_val, fill=cor_tit)
                canvas.create_text(cx_v, y_cur + int(144 * escala), text=t("roteiro_vazio_desc"), font=f_alm_desc, fill=cor_muted)
                _make_btn(t("roteiro_vazio_btn"), int(220 * escala), int(40 * escala), "primary", self.mostrar_explorar, cx_v - int(110 * escala), y_cur + int(182 * escala))
                canvas.configure(scrollregion=(0, 0, w_vis, max(win_h, y_cur + vazio_h + int(32 * escala))))
                _sync_bg_y()
                return

            # --- C. Grid 2/3 e 1/3 alinhado perfeitamente com os KPIs superiores ---
            col_gap = kpi_gap
            left_w = 2 * kpi_w + kpi_gap
            right_w = content_w - left_w - col_gap
            x_left = pad_x
            x_right = pad_x + left_w + col_gap

            y_left = y_cur
            y_right = y_cur

            rail_w = int(38 * escala)
            rail_cx = x_left + rail_w // 2
            card_x = x_left + rail_w + int(12 * escala)
            card_w = left_w - rail_w - int(12 * escala)
            card_h = int(152 * escala)

            def _desenhar_parada(local: Dict[str, Any], indice: int, horario: str, linha_abaixo: bool):
                nonlocal y_left
                meta = METADADOS_LOCAIS.get(local.get("id", ""), {})
                loc_t = traduzir_local(local, meta)
                loc_dur = f"📍 {local['bairro']}  •  {loc_t.get('duracao', local.get('duracao', '2h'))}"
                desc_curta = loc_t.get("subtitulo") or loc_t.get("descricao", local["descricao"])
                if len(desc_curta) > 130:
                    desc_curta = desc_curta[:127].rstrip() + "..."

                # Rail vertical + badge numérico #ff5c38
                badge_s = int(32 * escala)
                by_top = y_left + int(14 * escala)
                if indice > 1:
                    canvas.create_line(rail_cx, y_left, rail_cx, by_top, fill=cor_rail, width=2)
                if linha_abaixo:
                    canvas.create_line(rail_cx, by_top + badge_s, rail_cx, y_left + card_h + int(8 * escala), fill=cor_rail, width=2)

                ph_badge = ImageTk.PhotoImage(obter_pil_botao_acao(str(indice), badge_s, badge_s, "primary", False, modo, 10))
                canvas._rot_photos.append(ph_badge)
                canvas.create_image(rail_cx - badge_s // 2, by_top, anchor="nw", image=ph_badge)

                # Card Glassmorphism da Parada (normal & hover)
                pil_n = obter_pil_card_parada_roteiro(local.get("id", ""), local["nome"], horario, loc_dur, desc_curta, card_w, card_h, False, modo)
                pil_h = obter_pil_card_parada_roteiro(local.get("id", ""), local["nome"], horario, loc_dur, desc_curta, card_w, card_h, True, modo)
                ph_n = ImageTk.PhotoImage(pil_n)
                ph_h = ImageTk.PhotoImage(pil_h)
                canvas._rot_photos.extend([ph_n, ph_h])
                cid = canvas.create_image(card_x, y_left, anchor="nw", image=ph_n)

                # Botões compactos Ver Guia e X no topo direito do card
                vg_w, vg_h = int(84 * escala), int(28 * escala)
                rm_w = int(30 * escala)
                bx_rm = card_x + card_w - int(14 * escala) - rm_w
                bx_vg = bx_rm - int(6 * escala) - vg_w
                by_act = y_left + int(14 * escala)

                b_vg = _make_btn(t("btn_ver_guia"), vg_w, vg_h, "glass", lambda l=local: self.mostrar_detalhes(l, voltar=self.mostrar_roteiro), bx_vg, by_act, 8)
                b_rm = _make_btn("✕", rm_w, vg_h, "danger", lambda lid=local["id"]: self._remover_item_roteiro(lid), bx_rm, by_act, 8)

                canvas.tag_bind(cid, "<Enter>", lambda _e, i=cid, ih=ph_h: (canvas.itemconfigure(i, image=ih), canvas.configure(cursor="hand2")))
                canvas.tag_bind(cid, "<Leave>", lambda _e, i=cid, in_=ph_n: (canvas.itemconfigure(i, image=in_), canvas.configure(cursor="")))
                canvas.tag_bind(cid, "<Button-1>", lambda _e, l=local: self.mostrar_detalhes(l, voltar=self.mostrar_roteiro))
                canvas.tag_raise(b_vg)
                canvas.tag_raise(b_rm)

                y_left += card_h + int(6 * escala)

            def _desenhar_conector(texto: str):
                nonlocal y_left
                ch_conn = int(34 * escala)
                canvas.create_line(rail_cx, y_left - int(6 * escala), rail_cx, y_left + ch_conn + int(6 * escala), fill=cor_rail, width=2)
                tw_conn = f_conn.measure(texto) + int(22 * escala)
                ph_c = ImageTk.PhotoImage(obter_pil_painel_glass(tw_conn, int(26 * escala), raio=10, modo=modo))
                canvas._rot_photos.append(ph_c)
                canvas.create_image(card_x, y_left + int(4 * escala), anchor="nw", image=ph_c)
                canvas.create_text(card_x + int(11 * escala), y_left + int(17 * escala), text=texto, font=f_conn, fill=cor_muted, anchor="w")
                y_left += ch_conn + int(4 * escala)

            def _desenhar_almoco(linha_abaixo: bool):
                nonlocal y_left
                alm_h = int(86 * escala)
                badge_s = int(32 * escala)
                by_top = y_left + int(12 * escala)
                canvas.create_line(rail_cx, y_left - int(6 * escala), rail_cx, by_top, fill=cor_rail, width=2)
                if linha_abaixo:
                    canvas.create_line(rail_cx, by_top + badge_s, rail_cx, y_left + alm_h + int(8 * escala), fill=cor_rail, width=2)

                ph_ic = ImageTk.PhotoImage(obter_pil_painel_glass(badge_s, badge_s, raio=16, modo=modo, tint_amber=True))
                canvas._rot_photos.append(ph_ic)
                canvas.create_image(rail_cx - badge_s // 2, by_top, anchor="nw", image=ph_ic)
                canvas.create_text(rail_cx, by_top + badge_s // 2, text="🍽️", font=f_conn, fill=cor_amber)

                ph_alm = ImageTk.PhotoImage(obter_pil_painel_glass(card_w, alm_h, raio=14, modo=modo, tint_amber=True))
                canvas._rot_photos.append(ph_alm)
                canvas.create_image(card_x, y_left, anchor="nw", image=ph_alm)
                canvas.create_text(card_x + int(16 * escala), y_left + int(18 * escala), text=f"✦  {t('almoco_tag')}", font=f_alm_tag, fill=cor_amber, anchor="w")
                canvas.create_text(card_x + int(16 * escala), y_left + int(40 * escala), text=t("almoco_titulo"), font=f_alm_tit, fill=cor_tit, anchor="w")
                canvas.create_text(card_x + int(16 * escala), y_left + int(62 * escala), text=t("almoco_desc"), font=f_alm_desc, fill=cor_muted, anchor="w", width=card_w - int(32 * escala))
                y_left += alm_h + int(10 * escala)

            # Turno da Manhã (sem subtítulo)
            canvas.create_text(x_left, y_left + int(10 * escala), text=t("turno_manha_titulo"), font=f_turno, fill=cor_tit, anchor="w")
            y_left += int(28 * escala)

            paradas_manha = self.roteiro[:2]
            paradas_tarde = self.roteiro[2:]
            for idx, local in enumerate(paradas_manha, start=1):
                eh_ultimo_geral = (idx == total_paradas) and not paradas_tarde
                _desenhar_parada(local, idx, "08:00 – 10:30" if idx == 1 else "10:45 – 12:30", not eh_ultimo_geral)
                if idx == 1 and len(paradas_manha) > 1:
                    _desenhar_conector(t("conector_manha"))

            _desenhar_almoco(bool(paradas_tarde))

            if paradas_tarde:
                canvas.create_text(x_left, y_left + int(10 * escala), text=t("turno_tarde_titulo"), font=f_turno, fill=cor_tit, anchor="w")
                y_left += int(28 * escala)
                _desenhar_conector(t("conector_carro"))

                for idx, local in enumerate(paradas_tarde, start=3):
                    eh_ultimo = idx == total_paradas
                    horario_tarde = "14:30 – 17:30" if idx == 3 else ("18:30 – 22:00" if idx == 4 else "20:00 – 23:30")
                    _desenhar_parada(local, idx, horario_tarde, not eh_ultimo)
                    if not eh_ultimo:
                        _desenhar_conector(t("conector_tarde"))

            # --- Coluna Direita (Glassmorphism RGBA sem sobras) ---
            # 1. Traçado da Rota
            side_pad = int(16 * escala)
            cover_w = right_w - side_pad * 2
            cover_h = int(134 * escala)

            nomes_curtos = [loc.get("nome", "").replace("Mercado ", "").replace("Complexo ", "") for loc in self.roteiro]
            texto_sequencia = "  →  ".join(nomes_curtos[:4])
            if len(nomes_curtos) > 4:
                texto_sequencia += f"  (+{len(nomes_curtos) - 4})"

            seq_h = int(42 * escala)
            rota_h = (
                int(44 * escala)
                + cover_h
                + int(10 * escala)
                + seq_h
                + int(12 * escala)
                + int(36 * escala)
                + int(8 * escala)
                + int(36 * escala)
                + int(18 * escala)
            )
            ph_rota_glass = ImageTk.PhotoImage(obter_pil_painel_glass(right_w, rota_h, raio=16, modo=modo))
            canvas._rot_photos.append(ph_rota_glass)
            canvas.create_image(x_right, y_right, anchor="nw", image=ph_rota_glass)

            canvas.create_text(x_right + side_pad, y_right + int(22 * escala), text=t("rota_titulo"), font=f_side_tit, fill=cor_tit, anchor="w")

            sub_pill_txt = t("rota_subtitulo", n=total_paradas)
            pw_sub = f_side_pill.measure(sub_pill_txt) + int(16 * escala)
            ph_sub_pill = ImageTk.PhotoImage(obter_pil_painel_glass(pw_sub, int(22 * escala), raio=10, modo=modo))
            canvas._rot_photos.append(ph_sub_pill)
            canvas.create_image(x_right + right_w - side_pad - pw_sub, y_right + int(11 * escala), anchor="nw", image=ph_sub_pill)
            canvas.create_text(x_right + right_w - side_pad - pw_sub // 2, y_right + int(22 * escala), text=sub_pill_txt, font=f_side_pill, fill=cor_cyan)

            # Capa cinematográfica da rota
            id_capa_rota = self.roteiro[0].get("id", "estacao-das-docas")
            pil_cover = _carregar_foto_local_crop_2x(id_capa_rota, cover_w * 2, cover_h * 2).resize((cover_w, cover_h), Image.Resampling.LANCZOS)
            mask_cov = Image.new("L", (cover_w, cover_h), 0)
            ImageDraw.Draw(mask_cov).rounded_rectangle((0, 0, cover_w - 1, cover_h - 1), radius=int(12 * escala), fill=255)
            pil_cover.putalpha(mask_cov)
            ph_cover = ImageTk.PhotoImage(pil_cover)
            canvas._rot_photos.append(ph_cover)
            y_cov = y_right + int(42 * escala)
            canvas.create_image(x_right + side_pad, y_cov, anchor="nw", image=ph_cover)

            y_seq = y_cov + cover_h + int(10 * escala)
            ph_seq_box = ImageTk.PhotoImage(obter_pil_painel_glass(cover_w, seq_h, raio=10, modo=modo))
            canvas._rot_photos.append(ph_seq_box)
            canvas.create_image(x_right + side_pad, y_seq, anchor="nw", image=ph_seq_box)
            canvas.create_text(
                x_right + side_pad + int(10 * escala),
                y_seq + seq_h // 2,
                text=f"🧭 {texto_sequencia}",
                font=f_side_seq,
                fill=cor_cyan,
                anchor="w",
                width=cover_w - int(20 * escala),
            )

            rota_query = "/".join(f"{loc['nome']}+Belem+PA".replace(" ", "+") for loc in self.roteiro[:5])
            url_maps = f"https://www.google.com/maps/dir/{rota_query}" if len(self.roteiro) > 1 else f"https://maps.google.com/?q={self.roteiro[0]['nome']}+Belem"
            maps_w = cover_w
            y_btn_maps = y_seq + seq_h + int(12 * escala)
            _make_btn(
                t("btn_maps_rota"),
                maps_w,
                int(36 * escala),
                "primary",
                lambda u=url_maps: webbrowser.open(u),
                x_right + side_pad,
                y_btn_maps,
                10,
            )
            _make_btn(
                t("btn_tour_3d"),
                maps_w,
                int(36 * escala),
                "accent",
                self._abrir_tour_3d_belem,
                x_right + side_pad,
                y_btn_maps + int(44 * escala),
                10,
            )
            y_right += rota_h + int(14 * escala)

            # 2. Checklist "O que levar no dia" (Glass panel com interior alinhado)
            card_check = ctk.CTkFrame(canvas, fg_color=bg_glass_inner, bg_color=bg_glass_inner, corner_radius=0, border_width=0)
            topo_chk = ctk.CTkFrame(card_check, fg_color="transparent")
            topo_chk.pack(fill="x")
            ctk.CTkLabel(topo_chk, text=t("checklist_titulo"), font=fonte_titulo(15, "bold"), text_color=TEXT_TITLE).pack(side="left")

            prontos_ini = sum(1 for v in self._checklist_estado if v)
            pill_prog = ctk.CTkFrame(topo_chk, fg_color=TERTIARY_FIXED, corner_radius=8)
            pill_prog.pack(side="right")
            self.lbl_progresso_check = ctk.CTkLabel(
                pill_prog,
                text=t("checklist_progresso", prontos=prontos_ini, total=len(self._checklist_estado)),
                font=fonte(10, "bold"),
                text_color=ON_TERTIARY_FIXED,
                padx=8,
                pady=2,
            )
            self.lbl_progresso_check.pack()
            ctk.CTkLabel(card_check, text=t("checklist_sub"), font=fonte(11), text_color=TEXT_MUTED).pack(anchor="w", pady=(2, 6))

            textos_mochila = [t("check_1"), t("check_2"), t("check_3"), t("check_4")]
            self._checkbox_widgets: List[ctk.CTkCheckBox] = []
            for idx_c, txt in enumerate(textos_mochila):
                chk = ctk.CTkCheckBox(
                    card_check,
                    text=txt,
                    font=fonte(12),
                    text_color=TEXT,
                    fg_color=PRIMARY_BTN,
                    hover_color=PRIMARY_HOVER,
                    border_color=BTN_SECONDARY_BORDER,
                    corner_radius=5,
                    command=lambda i=idx_c: self._ao_alternar_checklist(i),
                )
                if self._checklist_estado[idx_c]:
                    chk.select()
                chk.pack(anchor="w", pady=4)
                self._checkbox_widgets.append(chk)

            card_check.update_idletasks()
            chk_h = card_check.winfo_reqheight() + int(26 * escala)
            ph_chk_glass = ImageTk.PhotoImage(obter_pil_painel_glass(right_w, chk_h, raio=16, modo=modo))
            canvas._rot_photos.append(ph_chk_glass)
            canvas.create_image(x_right, y_right, anchor="nw", image=ph_chk_glass)
            canvas.create_window(
                x_right + side_pad,
                y_right + int(13 * escala),
                anchor="nw",
                window=card_check,
                width=cover_w,
            )
            y_right += chk_h + int(14 * escala)

            # 3. Sugestões "+ Adicionar"
            sugestoes_disponiveis = [loc for loc in self.locais if not self._no_roteiro(loc)][:4]
            if sugestoes_disponiveis:
                row_sug_h = int(52 * escala)
                sug_h = int(46 * escala) + len(sugestoes_disponiveis) * (row_sug_h + int(6 * escala)) + int(10 * escala)
                ph_sug_glass = ImageTk.PhotoImage(obter_pil_painel_glass(right_w, sug_h, raio=16, modo=modo))
                canvas._rot_photos.append(ph_sug_glass)
                canvas.create_image(x_right, y_right, anchor="nw", image=ph_sug_glass)
                canvas.create_text(x_right + side_pad, y_right + int(22 * escala), text=t("sugestoes_titulo"), font=f_side_tit, fill=cor_tit, anchor="w")

                ys = y_right + int(44 * escala)
                for loc_sug in sugestoes_disponiveis:
                    ph_row = ImageTk.PhotoImage(obter_pil_painel_glass(cover_w, row_sug_h, raio=10, modo=modo))
                    canvas._rot_photos.append(ph_row)
                    canvas.create_image(x_right + side_pad, ys, anchor="nw", image=ph_row)
                    canvas.create_text(x_right + side_pad + int(10 * escala), ys + int(17 * escala), text=loc_sug["nome"], font=f_side_seq, fill=cor_tit, anchor="w")
                    canvas.create_text(x_right + side_pad + int(10 * escala), ys + int(36 * escala), text=f"📍 {loc_sug.get('bairro', 'Belém')}", font=f_side_pill, fill=cor_muted, anchor="w")
                    _make_btn(
                        t("btn_adicionar_curto"),
                        int(82 * escala),
                        int(28 * escala),
                        "primary",
                        lambda ls=loc_sug: self._adicionar_sugestao_rapida(ls),
                        x_right + right_w - side_pad - int(90 * escala),
                        ys + (row_sug_h - int(28 * escala)) // 2,
                        8,
                    )
                    ys += row_sug_h + int(6 * escala)
                y_right += sug_h

            total_h = max(y_left, y_right) + int(28 * escala)
            canvas.configure(scrollregion=(0, 0, w_vis, max(win_h, total_h)))
            _sync_bg_y()

        def _atualizar_bg_rot(w_vis: int, h_vis: int):
            w_vis = max(320, int(w_vis))
            h_vis = max(240, int(h_vis))
            if canvas._bg_size != (w_vis, h_vis):
                novo_bg = obter_fundo_degrade_inicio(w_vis, h_vis, modo=modo)
                canvas._bg_photo = ImageTk.PhotoImage(novo_bg)
                canvas._bg_size = (w_vis, h_vis)
                canvas.itemconfigure(bg_item, image=canvas._bg_photo)
            if abs(w_vis - canvas._layout_w) >= 10:
                _renderizar_roteiro_canvas(w_vis)

        def _ao_redim_rot(event):
            if canvas._resize_job is not None:
                canvas.after_cancel(canvas._resize_job)
            canvas._resize_job = canvas.after(60, lambda w=event.width, h=event.height: _atualizar_bg_rot(w, h))

        canvas.bind("<Configure>", _ao_redim_rot)
        _renderizar_roteiro_canvas(win_w)

    def _ao_alternar_checklist(self, indice: int):
        if 0 <= indice < len(self._checkbox_widgets):
            self._checklist_estado[indice] = bool(self._checkbox_widgets[indice].get())
            prontos = sum(1 for v in self._checklist_estado if v)
            if hasattr(self, "lbl_progresso_check") and self.lbl_progresso_check.winfo_exists():
                self.lbl_progresso_check.configure(
                    text=t("checklist_progresso", prontos=prontos, total=len(self._checklist_estado))
                )

    def _criar_divisor_periodo(self, master, titulo: str, subtitulo: str):
        divisor = ctk.CTkFrame(master, fg_color="transparent")
        divisor.pack(fill="x", pady=(10, 8))
        ctk.CTkLabel(divisor, text=titulo, font=fonte_titulo(16, "bold"), text_color=TEXT_TITLE).pack(anchor="w")
        ctk.CTkLabel(divisor, text=subtitulo, font=fonte(12), text_color=TEXT_MUTED).pack(anchor="w")

    def _criar_conector_deslocamento(self, master, texto: str):
        """Conector intermediário compacto em pílula integrado à trilha vertical da timeline."""
        wrap = ctk.CTkFrame(master, fg_color="transparent")
        wrap.pack(fill="x", pady=0)

        rail = ctk.CTkFrame(wrap, width=42, height=30, fg_color="transparent")
        rail.pack(side="left", padx=(0, 12))
        rail.pack_propagate(False)
        ctk.CTkFrame(rail, width=2, fg_color=LINE).pack(expand=True, fill="y")

        pill = ctk.CTkFrame(
            wrap,
            fg_color=("#F1F5F9", "#111929"),
            corner_radius=10,
            border_width=1,
            border_color=LINE_LIGHT,
        )
        pill.pack(side="left", pady=3)
        ctk.CTkLabel(
            pill,
            text=texto,
            font=fonte(11),
            text_color=TEXT_MUTED,
            padx=10,
            pady=3,
        ).pack()

    def _criar_card_almoco(self, master, mostrar_linha_abaixo: bool = True):
        """Card enxuto em tom âmbar sutil para pausa sugerida de almoço."""
        wrap = ctk.CTkFrame(master, fg_color="transparent")
        wrap.pack(fill="x", pady=3)

        rail = ctk.CTkFrame(wrap, width=42, fg_color="transparent")
        rail.pack(side="left", fill="y", padx=(0, 12))
        rail.pack_propagate(False)

        ctk.CTkFrame(rail, width=2, height=8, fg_color=LINE).pack()
        icone_almoco = ctk.CTkFrame(
            rail,
            width=32,
            height=32,
            corner_radius=16,
            fg_color=("#FEF3C7", "#3B2506"),
            border_width=1,
            border_color=("#F59E0B", "#D97706"),
        )
        icone_almoco.pack()
        icone_almoco.pack_propagate(False)
        ctk.CTkLabel(icone_almoco, text="🍽️", font=fonte(13)).pack(expand=True)
        if mostrar_linha_abaixo:
            ctk.CTkFrame(rail, width=2, fg_color=LINE).pack(expand=True, fill="y")

        card = ctk.CTkFrame(
            wrap,
            fg_color=("#FFFBEB", "#1a1712"),
            corner_radius=14,
            border_width=1,
            border_color=("#FDE68A", "#78350F"),
        )
        card.pack(side="left", fill="both", expand=True, pady=3)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16, pady=10)

        top_a = ctk.CTkFrame(inner, fg_color="transparent")
        top_a.pack(fill="x", pady=(0, 3))
        tag = ctk.CTkFrame(top_a, fg_color=("#FEF3C7", "#3B2506"), corner_radius=8)
        tag.pack(side="left", padx=(0, 8))
        ctk.CTkLabel(
            tag,
            text=f"✦  {t('almoco_tag')}",
            font=fonte(10, "bold"),
            text_color=("#B45309", "#FBBF24"),
            padx=8,
            pady=2,
        ).pack()

        ctk.CTkLabel(inner, text=t("almoco_titulo"), font=fonte(14, "bold"), text_color=TEXT_TITLE).pack(anchor="w")
        ctk.CTkLabel(
            inner,
            text=t("almoco_desc"),
            font=fonte(12),
            text_color=TEXT_MUTED,
            wraplength=540,
            justify="left",
        ).pack(anchor="w", pady=(2, 0))

    def _criar_card_timeline_parada(
        self,
        master,
        local: Dict[str, Any],
        indice: int,
        horario: str,
        mostrar_linha_abaixo: bool = True,
    ):
        """Card compacto da timeline com foto cinematográfica ampla e ações alinhadas no topo."""
        meta = METADADOS_LOCAIS.get(local.get("id", ""), {})
        loc_t = traduzir_local(local, meta)

        wrap = ctk.CTkFrame(master, fg_color="transparent")
        wrap.pack(fill="x", pady=2)

        # Trilha vertical esquerda conectando os números 1 -> 2 -> 3...
        rail = ctk.CTkFrame(wrap, width=42, fg_color="transparent")
        rail.pack(side="left", fill="y", padx=(0, 12))
        rail.pack_propagate(False)

        if indice > 1:
            ctk.CTkFrame(rail, width=2, height=12, fg_color=LINE).pack()
        else:
            ctk.CTkFrame(rail, width=2, height=12, fg_color="transparent").pack()

        num = ctk.CTkFrame(rail, width=34, height=34, corner_radius=10, fg_color=PRIMARY_BTN)
        num.pack()
        num.pack_propagate(False)
        ctk.CTkLabel(num, text=str(indice), font=fonte(13, "bold"), text_color="#FFFFFF").pack(expand=True)

        if mostrar_linha_abaixo:
            ctk.CTkFrame(rail, width=2, fg_color=LINE).pack(expand=True, fill="y")

        # Card Glass da Parada com foto ampla e sem espaços mortos
        card = ctk.CTkFrame(wrap, fg_color=CARD_GLASS, corner_radius=16, border_width=1, border_color=LINE)
        card.pack(side="left", fill="both", expand=True, pady=4)

        c_in = ctk.CTkFrame(card, fg_color="transparent")
        c_in.pack(fill="both", expand=True, padx=14, pady=12)

        # Foto cinematográfica ampla (196x124) com degradê suave na base
        img_thumb = obter_imagem_processada(
            local.get("id", ""),
            196,
            124,
            raio=12,
            gradiente_base=True,
        )
        lbl_thumb = ctk.CTkLabel(c_in, text="", image=img_thumb, cursor="hand2")
        lbl_thumb.pack(side="left", padx=(0, 14))
        lbl_thumb.bind("<Button-1>", lambda _e, l=local: self.mostrar_detalhes(l, voltar=self.mostrar_roteiro))

        info = ctk.CTkFrame(c_in, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True)

        # Linha superior: Título + Badge de Horário (esquerda) e Ações compactas (direita)
        topo_info = ctk.CTkFrame(info, fg_color="transparent")
        topo_info.pack(fill="x")

        topo_esq = ctk.CTkFrame(topo_info, fg_color="transparent")
        topo_esq.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(topo_esq, text=local["nome"], font=fonte_titulo(16, "bold"), text_color=TEXT_TITLE).pack(
            side="left", padx=(0, 8)
        )

        pill_hora = ctk.CTkFrame(topo_esq, fg_color=TAG_BG, corner_radius=10, border_width=1, border_color=TAG_BORDER)
        pill_hora.pack(side="left")
        ctk.CTkLabel(pill_hora, text=horario, font=fonte(10, "bold"), text_color=TAG_TEXT, padx=8, pady=2).pack()

        acoes = ctk.CTkFrame(topo_info, fg_color="transparent")
        acoes.pack(side="right", padx=(8, 0))

        self._criar_botao_degrade(
            acoes,
            t("btn_ver_guia"),
            84,
            30,
            estilo="glass",
            raio=8,
            command=lambda l=local: self.mostrar_detalhes(l, voltar=self.mostrar_roteiro),
        ).pack(side="left", padx=(0, 6))

        self._criar_botao_degrade(
            acoes,
            "✕",
            30,
            30,
            estilo="danger",
            raio=8,
            command=lambda lid=local["id"]: self._remover_item_roteiro(lid),
        ).pack(side="left")

        ctk.CTkLabel(
            info,
            text=f"📍 {local['bairro']}  •  {loc_t.get('duracao', local.get('duracao', '2h'))}",
            font=fonte(12),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", pady=(4, 6))

        desc_curta = loc_t.get("subtitulo") or loc_t.get("descricao", local["descricao"])
        if len(desc_curta) > 125:
            desc_curta = desc_curta[:122].rstrip() + "..."
        ctk.CTkLabel(
            info,
            text=desc_curta,
            font=fonte(12),
            text_color=TEXT,
            wraplength=460,
            justify="left",
        ).pack(anchor="w")

        card.bind("<Enter>", lambda _e, c=card: c.configure(border_color=ACCENT_ORANGE))
        card.bind("<Leave>", lambda _e, c=card: c.configure(border_color=LINE))

    def _abrir_tour_3d_belem(self):
        """Exporta o roteiro atual para JSON local e abre o Tour 3D dinâmico no navegador."""
        coords_locais = {
            "ver-o-peso": (-1.4522, -48.5034, 62, -25, 16.8),
            "feliz-lusitania": (-1.4543, -48.5056, 64, 32, 17.0),
            "mangal": (-1.4646, -48.5050, 58, -45, 16.6),
            "estacao-das-docas": (-1.4488, -48.5003, 62, 18, 16.9),
            "basilica-nazare": (-1.4526, -48.4813, 64, -15, 17.0),
            "teatro-da-paz": (-1.4525, -48.4937, 64, 20, 17.0),
            "praca-republica": (-1.4529, -48.4945, 58, -20, 16.7),
            "ilha-combu": (-1.4883, -48.4686, 56, 25, 15.8),
            "bistro-guajara-noturno": (-1.4452, -48.4910, 62, -30, 16.8),
        }
        coords_bairros = {
            "cidade velha": (-1.4550, -48.5045),
            "campina": (-1.4510, -48.4970),
            "nazaré": (-1.4526, -48.4813),
            "umarizal": (-1.4452, -48.4910),
            "região insular": (-1.4883, -48.4686),
        }

        paradas_payload: List[Dict[str, Any]] = []
        for idx, loc in enumerate(self.roteiro):
            lid = str(loc.get("id", ""))
            meta = METADADOS_LOCAIS.get(lid, {})
            loc_t = traduzir_local(loc, meta)
            cats = [traduzir_categoria(c) for c in loc.get("categoria", ["Passeio"])[:2]]
            categoria_txt = " & ".join(cats) if cats else "Belém"
            desc = (loc_t.get("subtitulo") or loc_t.get("descricao") or loc.get("descricao") or "").strip()
            if len(desc) > 210:
                desc = desc[:207].rstrip() + "..."

            if loc.get("lat") is not None and loc.get("lng") is not None:
                lat = float(loc["lat"])
                lng = float(loc["lng"])
                pitch, bearing, zoom = 62, (-25 if idx % 2 == 0 else 25), 16.8
            elif lid in coords_locais:
                lat, lng, pitch, bearing, zoom = coords_locais[lid]
            else:
                b_key = str(loc.get("bairro", "")).strip().lower()
                lat, lng = coords_bairros.get(b_key, (-1.4558, -48.5039))
                pitch, bearing, zoom = 60, (-20 if idx % 2 == 0 else 20), 16.6

            paradas_payload.append(
                {
                    "id": lid,
                    "nome": loc.get("nome", "Atração de Belém"),
                    "bairro": loc.get("bairro", "Belém, PA"),
                    "categoria": categoria_txt,
                    "descricao": desc,
                    "lat": lat,
                    "lng": lng,
                    "pitch": pitch,
                    "bearing": bearing,
                    "zoom": zoom,
                }
            )

        app_root = Path(__file__).resolve().parents[1]
        pasta_data = app_root / "data"
        pasta_data.mkdir(parents=True, exist_ok=True)
        (pasta_data / "tour_3d_roteiro.json").write_text(
            json.dumps(paradas_payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        if getattr(self, "_tour_3d_port", None) is None:
            import threading
            from functools import partial
            from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

            class _QuietRootHandler(SimpleHTTPRequestHandler):
                def log_message(self, format, *args):  # noqa: A002
                    pass

            handler = partial(_QuietRootHandler, directory=str(app_root))
            srv = ThreadingHTTPServer(("127.0.0.1", 0), handler)
            self._tour_3d_server = srv
            self._tour_3d_port = srv.server_address[1]
            threading.Thread(target=srv.serve_forever, daemon=True).start()

        webbrowser.open(
            f"http://127.0.0.1:{self._tour_3d_port}/assets/tour_3d_belem.html?v={int(time.time() * 1000)}"
        )

    def _adicionar_sugestao_rapida(self, local: Dict[str, Any]):
        self.roteiro = adicionar(self.roteiro, local, usuario_id=self.usuario_id)
        self._invalidar_cache_telas()
        self.mostrar_roteiro()
        self._toast(t("toast_add_roteiro", nome=local["nome"]))

    def _remover_item_roteiro(self, local_id: str):
        self.roteiro = remover(self.roteiro, local_id, usuario_id=self.usuario_id)
        self._invalidar_cache_telas()
        self.mostrar_roteiro()
        self._toast(t("toast_rem_generico"))

    def _otimizar_roteiro_ia(self):
        """Reordena o roteiro em fluxo geográfico e cronológico ideal (diurno -> noturno)."""
        ordem_ideal = [
            "ver-o-peso",
            "feliz-lusitania",
            "teatro-da-paz",
            "praca-republica",
            "mangal",
            "basilica-nazare",
            "ilha-combu",
            "estacao-das-docas",
            "bistro-guajara-noturno",
        ]
        self.roteiro.sort(key=lambda x: ordem_ideal.index(x.get("id")) if x.get("id") in ordem_ideal else 99)
        salvar_roteiro(self.roteiro)
        self.mostrar_roteiro()
        self._toast(t("toast_ia_otimizado"), cor_bg=TERTIARY_CONTAINER)

    def _confirmar_salvamento_banco(self):
        salvar_roteiro(self.roteiro)
        self._toast(t("toast_roteiro_salvo", n=len(self.roteiro)), cor_bg=TERTIARY_CONTAINER)

    def _confirmar_limpar_roteiro(self):
        self.roteiro = limpar(usuario_id=self.usuario_id)
        self._invalidar_cache_telas()
        self.mostrar_roteiro()
        self._toast(t("toast_roteiro_limpo"))

    def _criar_roteiro_vazio(self, master):
        vazio = ctk.CTkFrame(master, fg_color=CARD_GLASS, corner_radius=16, border_width=1, border_color=LINE)
        vazio.pack(fill="x", pady=24)

        vi = ctk.CTkFrame(vazio, fg_color="transparent")
        vi.pack(pady=48, padx=24)

        ctk.CTkLabel(vi, text="🗺️", font=fonte(48)).pack(pady=(0, 10))
        ctk.CTkLabel(vi, text=t("roteiro_vazio_titulo"), font=fonte_titulo(20, "bold"), text_color=TEXT_TITLE).pack(pady=(0, 6))
        ctk.CTkLabel(
            vi,
            text=t("roteiro_vazio_desc"),
            font=fonte(13),
            text_color=TEXT_MUTED,
            justify="center",
        ).pack(pady=(0, 20))

        self._criar_botao_degrade(
            vi,
            t("roteiro_vazio_btn"),
            220,
            40,
            estilo="primary",
            raio=10,
            command=self.mostrar_explorar,
        ).pack()

    # ==================================================================
    # 6. Aba "Mais Visitados" (Hub Clean com 2 Cards Responsivos)
    # ==================================================================
    def mostrar_mais_visitados(self):
        """Substitui a aba Mais Visitados por 2 cards proporcionais que abrem novas janelas."""
        self._marcar_aba_ativa("ranking")
        if "ranking" in self._telas_cache and self._telas_cache["ranking"].winfo_exists():
            self._exibir_frame_tela(self._telas_cache["ranking"])
            return

        self._limpar_conteudo()
        modo = self._modo_atual()
        bg_fallback = "#F8FAFC" if modo == "light" else "#060b14"

        tela_hub = ctk.CTkFrame(self.conteudo, fg_color=bg_fallback, corner_radius=0)
        self._telas_cache["ranking"] = tela_hub
        self._exibir_frame_tela(tela_hub)

        canvas = tk.Canvas(tela_hub, highlightthickness=0, bd=0, bg=bg_fallback)
        canvas.pack(fill="both", expand=True)

        try:
            escala = max(1.0, float(self._get_window_scaling()))
        except Exception:
            escala = 1.0

        win_w = max(720, self.winfo_width() or int(1280 * escala))
        win_h = max(460, (self.winfo_height() - int(110 * escala)) or int(680 * escala))
        gap_x = int(26 * escala)

        def _calcular_dimensoes_hub(w_vis: int, h_vis: int):
            pad_x = max(int(48 * escala), int(w_vis * 0.08))
            cw_max = min(int(500 * escala), (w_vis - 2 * pad_x - gap_x) // 2)
            cw_calc = max(int(290 * escala), cw_max)
            ch_calc = int(cw_calc * 0.65)
            max_ch = max(int(210 * escala), h_vis - int(90 * escala))
            if ch_calc > max_ch:
                ch_calc = max_ch
                cw_calc = max(int(290 * escala), int(ch_calc / 0.65))
            return cw_calc, ch_calc

        cw_init, ch_init = _calcular_dimensoes_hub(win_w, win_h)

        canvas._bg_photo = ImageTk.PhotoImage(obter_fundo_degrade_inicio(win_w, win_h, modo=modo))
        canvas._bg_size = (win_w, win_h)
        bg_item = canvas.create_image(0, 0, anchor="nw", image=canvas._bg_photo)

        item_alta = canvas.create_image(0, 0, anchor="nw")
        item_cal = canvas.create_image(0, 0, anchor="nw")
        canvas._hub_photos = []
        canvas._hub_size = (0, 0)
        canvas._resize_job = None

        def _bind_hub(item_id, img_n, img_h, callback):
            canvas.tag_bind(item_id, "<Enter>", lambda _e: (canvas.itemconfigure(item_id, image=img_h), canvas.configure(cursor="hand2")))
            canvas.tag_bind(item_id, "<Leave>", lambda _e: (canvas.itemconfigure(item_id, image=img_n), canvas.configure(cursor="")))
            canvas.tag_bind(item_id, "<Button-1>", lambda _e: callback())

        def _renderizar_hub(cw_t: int, ch_t: int):
            raio_c = int(16 * escala)
            ph_a_n = ImageTk.PhotoImage(
                obter_pil_card_destaque_home(
                    "alta",
                    t("destaque_alta_eyebrow"),
                    t("destaque_alta_titulo"),
                    t("destaque_alta_sub"),
                    cw_t,
                    ch_t,
                    hover=False,
                    modo=modo,
                    raio=raio_c,
                )
            )
            ph_a_h = ImageTk.PhotoImage(
                obter_pil_card_destaque_home(
                    "alta",
                    t("destaque_alta_eyebrow"),
                    t("destaque_alta_titulo"),
                    t("destaque_alta_sub"),
                    cw_t,
                    ch_t,
                    hover=True,
                    modo=modo,
                    raio=raio_c,
                )
            )
            ph_c_n = ImageTk.PhotoImage(
                obter_pil_card_destaque_home(
                    "calendario",
                    t("destaque_cal_eyebrow"),
                    t("destaque_cal_titulo"),
                    t("destaque_cal_sub"),
                    cw_t,
                    ch_t,
                    hover=False,
                    modo=modo,
                    raio=raio_c,
                )
            )
            ph_c_h = ImageTk.PhotoImage(
                obter_pil_card_destaque_home(
                    "calendario",
                    t("destaque_cal_eyebrow"),
                    t("destaque_cal_titulo"),
                    t("destaque_cal_sub"),
                    cw_t,
                    ch_t,
                    hover=True,
                    modo=modo,
                    raio=raio_c,
                )
            )
            canvas._hub_photos = [ph_a_n, ph_a_h, ph_c_n, ph_c_h]
            canvas._hub_size = (cw_t, ch_t)
            canvas.itemconfigure(item_alta, image=ph_a_n)
            canvas.itemconfigure(item_cal, image=ph_c_n)
            _bind_hub(item_alta, ph_a_n, ph_a_h, self.mostrar_locais_em_alta)
            _bind_hub(item_cal, ph_c_n, ph_c_h, self.mostrar_calendario_para)

        def _posicionar_hub(w_vis: int, h_vis: int):
            w_vis = max(640, w_vis)
            h_vis = max(360, h_vis)
            cw_cur, ch_cur = canvas._hub_size
            total_w = 2 * cw_cur + gap_x
            x_start = (w_vis - total_w) // 2
            y_start = max(int(24 * escala), (h_vis - ch_cur) // 2)
            canvas.coords(item_alta, x_start, y_start)
            canvas.coords(item_cal, x_start + cw_cur + gap_x, y_start)

        def _atualizar_hub(w_vis: int, h_vis: int):
            w_vis = max(320, w_vis)
            h_vis = max(240, h_vis)
            if canvas._bg_size != (w_vis, h_vis):
                canvas._bg_photo = ImageTk.PhotoImage(obter_fundo_degrade_inicio(w_vis, h_vis, modo=modo))
                canvas._bg_size = (w_vis, h_vis)
                canvas.itemconfigure(bg_item, image=canvas._bg_photo)
            cw_n, ch_n = _calcular_dimensoes_hub(w_vis, h_vis)
            cw_a, ch_a = canvas._hub_size
            if abs(cw_n - cw_a) >= 6 or abs(ch_n - ch_a) >= 6:
                _renderizar_hub(cw_n, ch_n)
            _posicionar_hub(w_vis, h_vis)

        def _ao_redim_hub(event):
            _posicionar_hub(event.width, event.height)
            if canvas._resize_job is not None:
                canvas.after_cancel(canvas._resize_job)
            canvas._resize_job = canvas.after(60, lambda w=event.width, h=event.height: _atualizar_hub(w, h))

        _renderizar_hub(cw_init, ch_init)
        _posicionar_hub(win_w, win_h)
        canvas.bind("<Configure>", _ao_redim_hub)

    # ==================================================================
    # 6A. Sub-tela Interna: "Locais em Alta em Belém" (Top 3 por Categoria)
    # ==================================================================
    def mostrar_locais_em_alta(self):
        """Renderiza o ranking de Locais em Alta dentro da própria janela principal sobre o degradê."""
        self._marcar_aba_ativa("ranking")
        self.aba_atual = "locais_alta"
        self._limpar_conteudo()

        modo = self._modo_atual()
        bg_fallback = "#F8FAFC" if modo == "light" else "#060b14"
        bg_glass_inner = "#FFFFFF" if modo == "light" else "#131b2d"
        cor_titulo = "#0F172A" if modo == "light" else "#FFFFFF"
        cor_muted = "#475569" if modo == "light" else "#CBD5E1"
        cor_orange = "#EA580C" if modo == "light" else "#FF784E"
        cor_cyan = "#0369A1" if modo == "light" else "#38BDF8"
        cor_verde = "#065F46" if modo == "light" else "#34D399"

        tela_rk = ctk.CTkFrame(self.conteudo, fg_color=bg_fallback, corner_radius=0)
        tela_rk.pack(fill="both", expand=True)

        canvas = tk.Canvas(tela_rk, highlightthickness=0, bd=0, bg=bg_fallback)
        scrollbar = ctk.CTkScrollbar(tela_rk, orientation="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        try:
            escala = max(1.0, float(self._get_window_scaling()))
        except Exception:
            escala = 1.0

        win_w = max(960, self.winfo_width() or int(1280 * escala))
        win_h = max(580, (self.winfo_height() - int(102 * escala)) or int(700 * escala))

        canvas._escala = escala
        canvas._modo = modo
        canvas._bg_glass_inner = bg_glass_inner
        canvas._cor_titulo = cor_titulo
        canvas._cor_cyan = cor_cyan
        canvas._cor_verde = cor_verde
        canvas._bg_photo = None
        canvas._bg_size = (0, 0)
        canvas._bg_resize_job = None
        canvas._cats_bg_photo = None
        canvas._cats_bg_size = (0, 0)
        canvas._fonte_bg_photo = None
        canvas._fonte_bg_size = (0, 0)
        canvas._rank_card_items = []
        canvas._rank_photos = []

        bg_pil = obter_fundo_degrade_inicio(win_w, win_h, modo=modo)
        canvas._bg_photo = ImageTk.PhotoImage(bg_pil)
        canvas._bg_size = (win_w, win_h)
        bg_item = canvas.create_image(0, 0, anchor="nw", image=canvas._bg_photo)

        def _sync_bg_y(*_args):
            canvas.coords(bg_item, 0, canvas.canvasy(0))
            canvas.tag_lower(bg_item)

        def _on_yscroll(*args):
            scrollbar.set(*args)
            _sync_bg_y()

        canvas.configure(yscrollcommand=_on_yscroll)

        # Botão Voltar diretamente no Canvas (sem frame opaco ao redor)
        bv_w, bv_h = int(94 * escala), int(36 * escala)
        bv_r = int(10 * escala)
        ph_voltar_n = ImageTk.PhotoImage(
            obter_pil_botao_acao(t("btn_voltar"), bv_w, bv_h, estilo="glass", hover=False, modo=modo, raio=bv_r)
        )
        ph_voltar_h = ImageTk.PhotoImage(
            obter_pil_botao_acao(t("btn_voltar"), bv_w, bv_h, estilo="glass", hover=True, modo=modo, raio=bv_r)
        )
        canvas._hdr_photos = [ph_voltar_n, ph_voltar_h]
        item_voltar = canvas.create_image(0, 0, anchor="nw", image=ph_voltar_n)
        canvas.tag_bind(item_voltar, "<Enter>", lambda _e: (canvas.itemconfigure(item_voltar, image=ph_voltar_h), canvas.configure(cursor="hand2")))
        canvas.tag_bind(item_voltar, "<Leave>", lambda _e: (canvas.itemconfigure(item_voltar, image=ph_voltar_n), canvas.configure(cursor="")))
        canvas.tag_bind(item_voltar, "<Button-1>", lambda _e: self.mostrar_mais_visitados())

        # Cabeçalho tipográfico direto sobre o degradê
        f_eyebrow = tkfont.Font(family=FONT_CORPO, size=-int(10.5 * escala), weight="bold")
        f_tit = tkfont.Font(family=FONT_TITULO, size=-int(26 * escala), weight="bold")
        f_sub = tkfont.Font(family=FONT_CORPO, size=-int(13 * escala))
        f_badge = tkfont.Font(family=FONT_CORPO, size=-int(11 * escala), weight="bold")
        f_top3 = tkfont.Font(family=FONT_TITULO, size=-int(18 * escala), weight="bold")
        canvas._f_badge = f_badge

        item_eyebrow = canvas.create_text(0, 0, text=t("ranking_eyebrow").upper(), font=f_eyebrow, fill=cor_orange, anchor="nw")
        item_titulo = canvas.create_text(0, 0, text=t("ranking_titulo"), font=f_tit, fill=cor_titulo, anchor="nw")
        item_sub = canvas.create_text(0, 0, text=t("ranking_subtitulo"), font=f_sub, fill=cor_muted, anchor="nw")

        item_fonte_bg = canvas.create_image(0, 0, anchor="nw")
        item_fonte_txt = canvas.create_text(0, 0, text="", font=f_badge, fill=cor_cyan, anchor="center")
        canvas._item_fonte_bg = item_fonte_bg
        canvas._item_fonte_txt = item_fonte_txt

        # Barra de Filtros por Categoria sobre painel Glassmorphism RGBA
        item_cats_bg = canvas.create_image(0, 0, anchor="nw")
        painel_cats = ctk.CTkFrame(
            canvas,
            fg_color=bg_glass_inner,
            bg_color=bg_glass_inner,
            corner_radius=0,
            border_width=0,
        )
        bc_in = ctk.CTkFrame(painel_cats, fg_color="transparent")
        bc_in.pack(fill="x", padx=6, pady=2)

        ctk.CTkLabel(bc_in, text=t("ranking_cat_label"), font=fonte(12, "bold"), text_color=TEXT_TITLE).pack(
            side="left", padx=(0, 12)
        )

        self.ranking_cat_botoes: Dict[str, ctk.CTkButton] = {}
        categorias_ordem = ["Todas", "Gastronomia", "Cultura", "História", "Passeio", "Natureza"]
        for chave_c in categorias_ordem:
            ativo = chave_c == self.ranking_categoria
            txt_c = traduzir_categoria(chave_c)
            larg_c = max(96, int(len(txt_c) * 8.5 + 32))
            btn = self._criar_botao_degrade(
                bc_in,
                txt_c,
                larg_c,
                34,
                estilo="primary" if ativo else "glass",
                raio=9,
                command=lambda c=chave_c: self._selecionar_categoria_ranking(c),
            )
            btn.pack(side="left", padx=(0, 8))
            self.ranking_cat_botoes[chave_c] = btn

        win_cats = canvas.create_window(0, 0, anchor="nw", window=painel_cats)

        # Subtítulo Top 3 direto sobre o degradê
        item_sub_top3 = canvas.create_text(0, 0, text="", font=f_top3, fill=cor_titulo, anchor="nw")
        canvas._item_sub_top3 = item_sub_top3

        def _on_mousewheel(event):
            if self.aba_atual == "locais_alta" and canvas.winfo_exists():
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
                _sync_bg_y()

        canvas.bind("<MouseWheel>", _on_mousewheel)
        canvas._mw_id = self.bind_all("<MouseWheel>", _on_mousewheel, add="+")

        def _reposicionar_ranking(w_vis: int):
            w_vis = max(720, int(w_vis))
            pad_x = int(32 * escala)
            content_w = w_vis - pad_x * 2
            y_topo = int(20 * escala)

            canvas.coords(item_voltar, pad_x, y_topo + int(10 * escala))
            x_txt = pad_x + bv_w + int(16 * escala)
            canvas.coords(item_eyebrow, x_txt, y_topo)
            canvas.coords(item_titulo, x_txt, y_topo + int(20 * escala))
            canvas.coords(item_sub, x_txt, y_topo + int(58 * escala))

            # Badge fonte MySQL / Local à direita
            txt_f = canvas.itemcget(item_fonte_txt, "text") or t("ranking_fonte_local")
            badge_w = max(int(140 * escala), f_badge.measure(txt_f) + int(28 * escala))
            badge_h = int(32 * escala)
            if canvas._fonte_bg_size != (badge_w, badge_h):
                fb_img = obter_pil_painel_glass(badge_w, badge_h, raio=int(10 * escala), modo=modo)
                canvas._fonte_bg_photo = ImageTk.PhotoImage(fb_img)
                canvas._fonte_bg_size = (badge_w, badge_h)
                canvas.itemconfigure(item_fonte_bg, image=canvas._fonte_bg_photo)
            bx = w_vis - pad_x - badge_w
            by = y_topo + int(14 * escala)
            canvas.coords(item_fonte_bg, bx, by)
            canvas.coords(item_fonte_txt, bx + badge_w // 2, by + badge_h // 2)

            # Barra de categorias glass
            y_cats = y_topo + int(94 * escala)
            inset_cx = int(14 * escala)
            inset_cy = int(10 * escala)
            painel_cats.update_idletasks()
            cats_inner_h = max(int(42 * escala), painel_cats.winfo_reqheight())
            cats_h = cats_inner_h + inset_cy * 2
            if canvas._cats_bg_size != (content_w, cats_h):
                cb_img = obter_pil_painel_glass(content_w, cats_h, raio=int(14 * escala), modo=modo)
                canvas._cats_bg_photo = ImageTk.PhotoImage(cb_img)
                canvas._cats_bg_size = (content_w, cats_h)
                canvas.itemconfigure(item_cats_bg, image=canvas._cats_bg_photo)
            canvas.coords(item_cats_bg, pad_x, y_cats)
            canvas.coords(win_cats, pad_x + inset_cx, y_cats + inset_cy)
            canvas.itemconfigure(win_cats, width=max(400, content_w - inset_cx * 2))

            y_sub_top3 = y_cats + cats_h + int(20 * escala)
            canvas.coords(item_sub_top3, pad_x, y_sub_top3)

            y_cur = y_sub_top3 + int(34 * escala)
            card_inset_x = int(18 * escala)
            card_inset_y = int(14 * escala)
            card_gap = int(14 * escala)
            canvas._rank_photos = []

            for cinfo in canvas._rank_card_items:
                frame = cinfo["frame"]
                frame.update_idletasks()
                req_h = max(int(78 * escala), frame.winfo_reqheight())
                card_h = req_h + card_inset_y * 2
                eh_top1 = cinfo.get("pos") == 1
                if cinfo.get("size") != (content_w, card_h):
                    c_pil = obter_pil_painel_glass(
                        content_w,
                        card_h,
                        raio=int(16 * escala),
                        hover=eh_top1,
                        modo=modo,
                        cor_borda_hover="#F59E0B",
                    )
                    c_ph = ImageTk.PhotoImage(c_pil)
                    cinfo["photo"] = c_ph
                    cinfo["size"] = (content_w, card_h)
                    canvas.itemconfigure(cinfo["bg_item"], image=c_ph)
                canvas._rank_photos.append(cinfo["photo"])
                canvas.coords(cinfo["bg_item"], pad_x, y_cur)
                canvas.coords(cinfo["win_item"], pad_x + card_inset_x, y_cur + card_inset_y)
                canvas.itemconfigure(cinfo["win_item"], width=max(400, content_w - card_inset_x * 2))
                y_cur += card_h + card_gap

            canvas.configure(scrollregion=(0, 0, w_vis, max(win_h, y_cur + int(28 * escala))))
            _sync_bg_y()

        def _atualizar_bg_ranking(w_vis: int, h_vis: int):
            w_vis = max(320, int(w_vis))
            h_vis = max(240, int(h_vis))
            if canvas._bg_size != (w_vis, h_vis):
                novo_bg = obter_fundo_degrade_inicio(w_vis, h_vis, modo=modo)
                canvas._bg_photo = ImageTk.PhotoImage(novo_bg)
                canvas._bg_size = (w_vis, h_vis)
                canvas.itemconfigure(bg_item, image=canvas._bg_photo)
            _reposicionar_ranking(w_vis)

        def _ao_redim_ranking(event):
            _reposicionar_ranking(event.width)
            if canvas._bg_resize_job is not None:
                canvas.after_cancel(canvas._bg_resize_job)
            canvas._bg_resize_job = canvas.after(
                60, lambda w=event.width, h=event.height: _atualizar_bg_ranking(w, h)
            )

        self._ranking_canvas = canvas
        self._ranking_reposicionar = _reposicionar_ranking
        canvas.bind("<Configure>", _ao_redim_ranking)

        self._renderizar_ranking()

    def _selecionar_categoria_ranking(self, categoria: str):
        self.ranking_categoria = categoria
        for chave_c, btn in self.ranking_cat_botoes.items():
            ativo = chave_c == categoria
            self._atualizar_botao_degrade(btn, estilo="primary" if ativo else "glass")
        self._renderizar_ranking()

    def _renderizar_ranking(self):
        canvas = getattr(self, "_ranking_canvas", None)
        if canvas is None or not canvas.winfo_exists():
            return

        for cinfo in getattr(canvas, "_rank_card_items", []):
            canvas.delete(cinfo["bg_item"])
            canvas.delete(cinfo["win_item"])
            if cinfo["frame"].winfo_exists():
                cinfo["frame"].destroy()
        canvas._rank_card_items = []
        canvas._rank_photos = []

        bg_glass_inner = getattr(canvas, "_bg_glass_inner", "#131b2d")
        top3, conectado_mysql = obter_top3_por_categoria_db(self.ranking_categoria)

        canvas.itemconfigure(
            canvas._item_fonte_txt,
            text=t("ranking_fonte_mysql") if conectado_mysql else t("ranking_fonte_local"),
            fill=canvas._cor_verde if conectado_mysql else canvas._cor_cyan,
        )

        if self.ranking_categoria == "Todas":
            canvas.itemconfigure(canvas._item_sub_top3, text=t("ranking_top3_todas"))
        else:
            canvas.itemconfigure(
                canvas._item_sub_top3,
                text=t("ranking_top3_titulo", cat=traduzir_categoria(self.ranking_categoria)),
            )

        if not top3:
            vazio = ctk.CTkFrame(
                canvas,
                fg_color=bg_glass_inner,
                bg_color=bg_glass_inner,
                corner_radius=0,
                border_width=0,
            )
            ctk.CTkLabel(vazio, text=t("ranking_vazio"), font=fonte(14), text_color=TEXT_MUTED, pady=30).pack(
                fill="x", expand=True
            )
            bg_v = canvas.create_image(0, 0, anchor="nw")
            win_v = canvas.create_window(0, 0, anchor="nw", window=vazio)
            canvas._rank_card_items.append({"bg_item": bg_v, "win_item": win_v, "frame": vazio, "pos": 0, "size": (0, 0)})
            w_cur = canvas.winfo_width()
            self._ranking_reposicionar(w_cur if w_cur > 100 else max(960, self.winfo_width() or 1280))
            return

        max_visitas = max(item["visitas"] for item in top3) or 1
        locais_por_id = {l["id"]: l for l in self.locais}

        for item in top3:
            pos = item["posicao"]
            loc_obj = locais_por_id.get(item["local_id"])

            card = ctk.CTkFrame(
                canvas,
                fg_color=bg_glass_inner,
                bg_color=bg_glass_inner,
                corner_radius=0,
                border_width=0,
            )

            row_in = ctk.CTkFrame(card, fg_color="transparent")
            row_in.pack(fill="x", padx=4, pady=2)

            if pos == 1:
                medalha_bg, medalha_txt, medalha_fg = "#F59E0B", f"🥇 {t('ranking_pos_1')}", "#0F172A"
            elif pos == 2:
                medalha_bg, medalha_txt, medalha_fg = "#CBD5E1", f"🥈 {t('ranking_pos_2')}", "#0F172A"
            else:
                medalha_bg, medalha_txt, medalha_fg = "#D97706", f"🥉 {t('ranking_pos_3')}", "#FFFFFF"

            pos_box = ctk.CTkFrame(row_in, width=72, height=52, corner_radius=12, fg_color=medalha_bg)
            pos_box.pack(side="left", padx=(0, 14))
            pos_box.pack_propagate(False)
            ctk.CTkLabel(pos_box, text=medalha_txt, font=fonte(15, "bold"), text_color=medalha_fg).pack(expand=True)

            img_thumb = obter_imagem_processada(item["local_id"], 116, 74, raio=12)
            ctk.CTkLabel(row_in, text="", image=img_thumb).pack(side="left", padx=(0, 16))

            info_box = ctk.CTkFrame(row_in, fg_color="transparent")
            info_box.pack(side="left", fill="both", expand=True, padx=(0, 14))

            titulo_row = ctk.CTkFrame(info_box, fg_color="transparent")
            titulo_row.pack(fill="x")
            ctk.CTkLabel(titulo_row, text=item["nome"], font=fonte_titulo(17, "bold"), text_color=TEXT_TITLE).pack(
                side="left", padx=(0, 10)
            )

            for c_nome in [traduzir_categoria(c) for c in item.get("categoria", [])[:2]]:
                badge = ctk.CTkFrame(titulo_row, fg_color=TAG_BG, corner_radius=10, border_width=1, border_color=TAG_BORDER)
                badge.pack(side="left", padx=(0, 6))
                ctk.CTkLabel(badge, text=c_nome, font=fonte(10, "bold"), text_color=TAG_TEXT, padx=10, pady=2).pack()

            cor_barra = AMBER if pos == 1 else (ACCENT_ORANGE if pos == 2 else ACCENT_CYAN)
            barra = ctk.CTkProgressBar(
                info_box,
                height=8,
                corner_radius=4,
                fg_color=PANEL_SUBTLE,
                progress_color=cor_barra,
            )
            barra.set(item["visitas"] / max_visitas)
            barra.pack(fill="x", padx=(0, 24), pady=(10, 0))

            metrics_box = ctk.CTkFrame(row_in, fg_color="transparent", width=170)
            metrics_box.pack(side="left", padx=(0, 14))

            vis_fmt = f"{item['visitas']:,}".replace(",", ".")
            ctk.CTkLabel(
                metrics_box,
                text=t("ranking_visitas_qtd", n=vis_fmt),
                font=fonte_titulo(16, "bold"),
                text_color=TEXT_KPI,
            ).pack(anchor="e")
            ctk.CTkLabel(
                metrics_box,
                text=f"★ {item['nota_media']:.2f}",
                font=fonte(13, "bold"),
                text_color=AMBER,
            ).pack(anchor="e", pady=(2, 0))

            if loc_obj is not None:
                acoes = ctk.CTkFrame(row_in, fg_color="transparent")
                acoes.pack(side="right")

                presente = self._no_roteiro(loc_obj)
                btn_rot = self._criar_botao_degrade(
                    acoes,
                    t("btn_no_roteiro") if presente else t("btn_add_roteiro"),
                    118,
                    36,
                    estilo="success" if presente else "primary",
                    raio=9,
                )
                btn_rot.configure(command=lambda l=loc_obj, b=btn_rot: self.alternar_roteiro_btn(l, b, estilo="card"))
                btn_rot.pack(side="left", padx=(0, 8))

                self._criar_botao_degrade(
                    acoes,
                    t("btn_detalhes"),
                    94,
                    36,
                    estilo="glass",
                    raio=9,
                    command=lambda l=loc_obj: self.mostrar_detalhes(l, voltar=self.mostrar_locais_em_alta),
                ).pack(side="left")

            bg_c = canvas.create_image(0, 0, anchor="nw")
            win_c = canvas.create_window(0, 0, anchor="nw", window=card)
            canvas._rank_card_items.append({"bg_item": bg_c, "win_item": win_c, "frame": card, "pos": pos, "size": (0, 0)})

        w_cur = canvas.winfo_width()
        self._ranking_reposicionar(w_cur if w_cur > 100 else max(960, self.winfo_width() or 1280))

    # ==================================================================
    # 6B. Sub-tela Interna: "Calendário Turístico do Pará" (Foco 1 Mês + Prévia)
    # ==================================================================
    def mostrar_calendario_para(self):
        """Renderiza o Calendário Turístico sobre o fundo degradê com seletor superior, card grande e prévia desfocada."""
        self._marcar_aba_ativa("ranking")
        self.aba_atual = "calendario"
        self._limpar_conteudo()

        if getattr(self, "_cal_mes_selecionado", None) is None:
            self._cal_mes_selecionado = datetime.now().month

        modo = self._modo_atual()
        bg_fallback = "#F8FAFC" if modo == "light" else "#060b14"
        bg_glass_inner = "#FFFFFF" if modo == "light" else "#131b2d"
        cor_titulo = "#0F172A" if modo == "light" else "#FFFFFF"
        cor_muted = "#475569" if modo == "light" else "#CBD5E1"
        cor_orange_soft = "#EA580C" if modo == "light" else "#FF784E"

        tela_cal = ctk.CTkFrame(self.conteudo, fg_color=bg_fallback, corner_radius=0)
        tela_cal.pack(fill="both", expand=True)

        canvas = tk.Canvas(tela_cal, highlightthickness=0, bd=0, bg=bg_fallback)
        scrollbar = ctk.CTkScrollbar(tela_cal, orientation="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        try:
            escala = max(1.0, float(self._get_window_scaling()))
        except Exception:
            escala = 1.0

        win_w = max(960, self.winfo_width() or int(1280 * escala))
        win_h = max(580, (self.winfo_height() - int(102 * escala)) or int(700 * escala))

        canvas._escala = escala
        canvas._modo = modo
        canvas._bg_photo = None
        canvas._bg_size = (0, 0)
        canvas._bg_resize_job = None
        canvas._barra_bg_photo = None
        canvas._barra_bg_size = (0, 0)
        canvas._cal_main_bg_photo = None
        canvas._cal_main_bg_state = None
        canvas._cal_prev_photo = None
        canvas._cal_prev_state = None
        canvas._cal_main_size = (int(860 * escala), int(400 * escala))
        canvas._cal_preview_size = (int(260 * escala), int(400 * escala))

        bg_pil = obter_fundo_degrade_inicio(win_w, win_h, modo=modo)
        canvas._bg_photo = ImageTk.PhotoImage(bg_pil)
        canvas._bg_size = (win_w, win_h)
        bg_item = canvas.create_image(0, 0, anchor="nw", image=canvas._bg_photo)

        def _sync_bg_y(*_args):
            canvas.coords(bg_item, 0, canvas.canvasy(0))
            canvas.tag_lower(bg_item)

        def _on_yscroll(*args):
            scrollbar.set(*args)
            _sync_bg_y()

        canvas.configure(yscrollcommand=_on_yscroll)

        # 1. Cabeçalho diretamente sobre o degradê (sem frame opaco)
        bv_w, bv_h = int(94 * escala), int(36 * escala)
        bv_r = int(10 * escala)
        ph_voltar_n = ImageTk.PhotoImage(
            obter_pil_botao_acao(t("btn_voltar"), bv_w, bv_h, estilo="glass", hover=False, modo=modo, raio=bv_r)
        )
        ph_voltar_h = ImageTk.PhotoImage(
            obter_pil_botao_acao(t("btn_voltar"), bv_w, bv_h, estilo="glass", hover=True, modo=modo, raio=bv_r)
        )
        canvas._hdr_photos = [ph_voltar_n, ph_voltar_h]

        item_voltar = canvas.create_image(0, 0, anchor="nw", image=ph_voltar_n)
        canvas.tag_bind(item_voltar, "<Enter>", lambda _e: (canvas.itemconfigure(item_voltar, image=ph_voltar_h), canvas.configure(cursor="hand2")))
        canvas.tag_bind(item_voltar, "<Leave>", lambda _e: (canvas.itemconfigure(item_voltar, image=ph_voltar_n), canvas.configure(cursor="")))
        canvas.tag_bind(item_voltar, "<Button-1>", lambda _e: self.mostrar_mais_visitados())

        cal_w, cal_h = int(48 * escala), int(48 * escala)
        pil_cal_hdr = obter_pil_icone_calendario_3d("header_calendario.png", cal_w, cal_h)
        item_cal_hdr = None
        if pil_cal_hdr is not None:
            ph_cal_hdr = ImageTk.PhotoImage(pil_cal_hdr)
            canvas._hdr_photos.append(ph_cal_hdr)
            item_cal_hdr = canvas.create_image(0, 0, anchor="nw", image=ph_cal_hdr)

        bar_v_item = canvas.create_rectangle(0, 0, max(2, int(3 * escala)), int(46 * escala), fill="#F97316", outline="")

        f_tit = tkfont.Font(family=FONT_TITULO, size=-int(24 * escala), weight="bold")
        f_sub = tkfont.Font(family=FONT_CORPO, size=-int(13 * escala))
        titulo_completo = t("cal_titulo")
        partes_tit = titulo_completo.rsplit(" ", 2)
        if len(partes_tit) == 3:
            parte_1 = partes_tit[0] + " "
            parte_2 = f"{partes_tit[1]} {partes_tit[2]}"
        else:
            parte_1, parte_2 = titulo_completo, ""
        parte_1_w = f_tit.measure(parte_1)

        item_tit_1 = canvas.create_text(0, 0, text=parte_1, font=f_tit, fill=cor_titulo, anchor="nw")
        item_tit_2 = canvas.create_text(0, 0, text=parte_2, font=f_tit, fill=cor_orange_soft, anchor="nw") if parte_2 else None
        item_sub = canvas.create_text(0, 0, text=t("cal_subtitulo"), font=f_sub, fill=cor_muted, anchor="nw")
        bar_h_item = canvas.create_rectangle(0, 0, int(56 * escala), max(3, int(4 * escala)), fill="#F97316", outline="")

        ver_w, ver_h = int(180 * escala), int(78 * escala)
        pil_ver_hdr = obter_pil_icone_calendario_3d("header_ver_o_peso.png", ver_w, ver_h)
        item_ver_hdr = None
        if pil_ver_hdr is not None:
            ph_ver_hdr = ImageTk.PhotoImage(pil_ver_hdr)
            canvas._hdr_photos.append(ph_ver_hdr)
            item_ver_hdr = canvas.create_image(0, 0, anchor="nw", image=ph_ver_hdr)

        # 2. Barra Superior de Seletor Rápido dos 12 Meses sobre Glass RGBA
        item_barra_bg = canvas.create_image(0, 0, anchor="nw")
        bm_grid = ctk.CTkFrame(
            canvas,
            fg_color=bg_glass_inner,
            bg_color=bg_glass_inner,
            corner_radius=0,
            border_width=0,
        )

        mes_atual_sistema = datetime.now().month
        self._cal_nav_botoes: Dict[int, ctk.CTkButton] = {}
        for m in range(1, 13):
            nome_m = t(f"cal_mes_{m}")
            rotulo_btn = f"• {nome_m}" if m == mes_atual_sistema else nome_m
            ativo = m == self._cal_mes_selecionado
            btn_m = self._criar_botao_degrade(
                bm_grid,
                rotulo_btn,
                88,
                30,
                estilo="primary" if ativo else "glass",
                raio=10,
                command=lambda mes=m: self._selecionar_mes_calendario(mes),
            )
            self._cal_nav_botoes[m] = btn_m

        self._cal_nav_cols = 0

        def _rearranjar_barra_meses(larg_disp: int):
            cols = 12 if larg_disp >= int(1080 * escala) else 6
            if cols == self._cal_nav_cols:
                return
            self._cal_nav_cols = cols
            for c_i in range(12):
                bm_grid.grid_columnconfigure(c_i, weight=1 if c_i < cols else 0)
            for idx_m in range(1, 13):
                b_m = self._cal_nav_botoes[idx_m]
                b_m.grid_forget()
                b_m.grid(row=(idx_m - 1) // cols, column=(idx_m - 1) % cols, padx=2, pady=3)

        win_barra = canvas.create_window(0, 0, anchor="nw", window=bm_grid)

        # 3. Palco Principal (74% Card Glass RGBA + 26% Prévia Desfocada RGBA direta no Canvas)
        canvas._cal_main_bg_item = canvas.create_image(0, 0, anchor="nw")
        self._cal_card_principal = ctk.CTkFrame(
            canvas,
            fg_color=bg_glass_inner,
            bg_color=bg_glass_inner,
            corner_radius=0,
            border_width=0,
        )

        cp_in = ctk.CTkFrame(self._cal_card_principal, fg_color="transparent")
        cp_in.pack(fill="both", expand=True, padx=10, pady=8)

        # Topo do Card Principal
        cp_topo = ctk.CTkFrame(cp_in, fg_color="transparent")
        cp_topo.pack(fill="x", pady=(0, 18))

        self._cal_lbl_pill = ctk.CTkLabel(cp_topo, text="")
        self._cal_lbl_pill.pack(side="left")

        self._cal_badge_temp = ctk.CTkFrame(cp_topo, corner_radius=10)
        self._cal_badge_temp.pack(side="left", padx=(10, 0))
        self._cal_lbl_temp = ctk.CTkLabel(self._cal_badge_temp, text="", font=fonte(11, "bold"), padx=12, pady=4)
        self._cal_lbl_temp.pack()

        self._cal_badge_atual = ctk.CTkFrame(
            cp_topo,
            fg_color=PRIMARY_SOFT,
            corner_radius=10,
            border_width=1,
            border_color="#F97316",
        )
        self._cal_lbl_atual = ctk.CTkLabel(
            self._cal_badge_atual,
            text=t("cal_mes_atual"),
            font=fonte(10, "bold"),
            text_color=ACCENT_ORANGE_SOFT,
            padx=10,
            pady=3,
        )
        self._cal_lbl_atual.pack()

        quick_nav = ctk.CTkFrame(cp_topo, fg_color="transparent")
        quick_nav.pack(side="right")
        self._criar_botao_degrade(
            quick_nav,
            "←",
            38,
            34,
            estilo="glass",
            raio=10,
            command=lambda: self._selecionar_mes_calendario(((self._cal_mes_selecionado - 2) % 12) + 1),
        ).pack(side="left", padx=(0, 6))
        self._criar_botao_degrade(
            quick_nav,
            "→",
            38,
            34,
            estilo="primary",
            raio=10,
            command=lambda: self._selecionar_mes_calendario((self._cal_mes_selecionado % 12) + 1),
        ).pack(side="left")

        # Corpo Central: Barra Laranja + Texto Amplo à Esquerda | Escultura 3D Grande à Direita
        cp_body = ctk.CTkFrame(cp_in, fg_color="transparent")
        cp_body.pack(fill="both", expand=True, pady=(4, 18))
        cp_body.grid_columnconfigure(0, weight=58)
        cp_body.grid_columnconfigure(1, weight=42)
        cp_body.grid_rowconfigure(0, weight=1)

        txt_wrap = ctk.CTkFrame(cp_body, fg_color="transparent")
        txt_wrap.grid(row=0, column=0, sticky="nsew", padx=(0, 18))

        ctk.CTkFrame(txt_wrap, width=4, corner_radius=2, fg_color="#F97316").pack(
            side="left", fill="y", padx=(0, 18), pady=6
        )

        self._cal_lbl_desc = ctk.CTkLabel(
            txt_wrap,
            text="",
            font=fonte(18),
            text_color=TEXT,
            wraplength=440,
            justify="left",
            anchor="w",
        )
        self._cal_lbl_desc.pack(side="left", fill="both", expand=True)

        self._cal_lbl_ico = ctk.CTkLabel(cp_body, text="")
        self._cal_lbl_ico.grid(row=0, column=1, sticky="se", padx=(8, 4), pady=(4, 0))

        # Caixa Discreta de Recomendação Inteligente e Tendência de Preços (baseada no banco)
        self._cal_rec_box = ctk.CTkFrame(
            cp_in,
            fg_color=("#F8FAFC", "#0e1525"),
            corner_radius=12,
            border_width=1,
            border_color=LINE,
        )
        self._cal_rec_box.pack(fill="x", pady=(0, 14))

        rec_in = ctk.CTkFrame(self._cal_rec_box, fg_color="transparent")
        rec_in.pack(fill="x", padx=14, pady=10)

        rec_top = ctk.CTkFrame(rec_in, fg_color="transparent")
        rec_top.pack(fill="x", pady=(0, 5))

        self._cal_rec_badge = ctk.CTkFrame(rec_top, corner_radius=8)
        self._cal_rec_badge.pack(side="left")
        self._cal_rec_lbl_badge = ctk.CTkLabel(
            self._cal_rec_badge,
            text="",
            font=fonte(11, "bold"),
            padx=10,
            pady=3,
        )
        self._cal_rec_lbl_badge.pack()

        self._cal_rec_lbl_dica = ctk.CTkLabel(
            rec_in,
            text="",
            font=fonte(12),
            text_color=TEXT_MUTED,
            wraplength=560,
            justify="left",
            anchor="w",
        )
        self._cal_rec_lbl_dica.pack(fill="x", anchor="w")

        # Rodapé de Controles do Card Principal
        cp_foot = ctk.CTkFrame(cp_in, fg_color="transparent")
        cp_foot.pack(fill="x")

        self._criar_botao_degrade(
            cp_foot,
            t("cal_btn_anterior"),
            158,
            38,
            estilo="glass",
            raio=10,
            command=lambda: self._selecionar_mes_calendario(((self._cal_mes_selecionado - 2) % 12) + 1),
        ).pack(side="left")

        self._cal_lbl_contador = ctk.CTkLabel(cp_foot, text="01 / 12", font=fonte(13, "bold"), text_color=TEXT_MUTED)
        self._cal_lbl_contador.pack(side="left", expand=True)

        self._criar_botao_degrade(
            cp_foot,
            t("cal_btn_proximo"),
            158,
            38,
            estilo="primary",
            raio=10,
            command=lambda: self._selecionar_mes_calendario((self._cal_mes_selecionado % 12) + 1),
        ).pack(side="right")

        win_main = canvas.create_window(0, 0, anchor="nw", window=self._cal_card_principal)

        # Prévia Parcial Desfocada do Próximo Mês diretamente no Canvas (transparência RGBA real)
        canvas._cal_prev_item = canvas.create_image(0, 0, anchor="nw")
        canvas.tag_bind(canvas._cal_prev_item, "<Enter>", lambda _e: canvas.configure(cursor="hand2"))
        canvas.tag_bind(canvas._cal_prev_item, "<Leave>", lambda _e: canvas.configure(cursor=""))
        canvas.tag_bind(
            canvas._cal_prev_item,
            "<Button-1>",
            lambda _e: self._selecionar_mes_calendario((self._cal_mes_selecionado % 12) + 1),
        )

        def _on_mousewheel(event):
            if self.aba_atual == "calendario" and canvas.winfo_exists():
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
                _sync_bg_y()

        canvas.bind("<MouseWheel>", _on_mousewheel)
        canvas._mw_id = self.bind_all("<MouseWheel>", _on_mousewheel, add="+")

        def _reposicionar_calendario(w_vis: int, h_vis: Optional[int] = None, atualizar_midia: bool = True):
            w_vis = max(720, int(w_vis))
            h_disp = max(460, int(h_vis if h_vis is not None else (canvas.winfo_height() or win_h)))
            pad_x = int(28 * escala)
            content_w = w_vis - pad_x * 2
            y_topo = int(16 * escala)

            # 1. Posicionar Cabeçalho no Canvas
            x_cur = pad_x
            canvas.coords(item_voltar, x_cur, y_topo + int(16 * escala))
            x_cur += bv_w + int(14 * escala)

            if item_cal_hdr is not None:
                canvas.coords(item_cal_hdr, x_cur, y_topo + int(10 * escala))
                x_cur += cal_w + int(12 * escala)

            bar_v_h = int(46 * escala)
            canvas.coords(bar_v_item, x_cur, y_topo + int(10 * escala), x_cur + max(2, int(3 * escala)), y_topo + int(10 * escala) + bar_v_h)
            x_cur += max(2, int(3 * escala)) + int(14 * escala)

            canvas.coords(item_tit_1, x_cur, y_topo + int(2 * escala))
            if item_tit_2 is not None:
                canvas.coords(item_tit_2, x_cur + parte_1_w, y_topo + int(2 * escala))
            canvas.coords(item_sub, x_cur, y_topo + int(34 * escala))
            canvas.coords(
                bar_h_item,
                x_cur,
                y_topo + int(56 * escala),
                x_cur + int(56 * escala),
                y_topo + int(56 * escala) + max(3, int(4 * escala)),
            )

            if item_ver_hdr is not None:
                canvas.coords(item_ver_hdr, w_vis - pad_x - ver_w, y_topo)

            # 2. Barra Superior dos 12 Meses
            y_barra = y_topo + int(82 * escala)
            _rearranjar_barra_meses(content_w)
            inset_bx = int(12 * escala)
            inset_by = int(8 * escala)
            bm_grid.update_idletasks()
            barra_inner_h = max(int(36 * escala), bm_grid.winfo_reqheight())
            barra_h = barra_inner_h + inset_by * 2
            if canvas._barra_bg_size != (content_w, barra_h):
                bb_img = obter_pil_painel_glass(content_w, barra_h, raio=int(14 * escala), modo=modo)
                canvas._barra_bg_photo = ImageTk.PhotoImage(bb_img)
                canvas._barra_bg_size = (content_w, barra_h)
                canvas.itemconfigure(item_barra_bg, image=canvas._barra_bg_photo)
            canvas.coords(item_barra_bg, pad_x, y_barra)
            canvas.coords(win_barra, pad_x + inset_bx, y_barra + inset_by)
            canvas.itemconfigure(win_barra, width=max(400, content_w - inset_bx * 2))

            # 3. Palco Principal (Card 74% + Prévia 26%)
            y_stage = y_barra + barra_h + int(16 * escala)
            gap_stage = int(14 * escala)
            main_w = int((content_w - gap_stage) * 0.74)
            prev_w = max(int(180 * escala), content_w - gap_stage - main_w)

            main_inset_x = int(20 * escala)
            main_inset_y = int(16 * escala)
            self._cal_lbl_desc.configure(wraplength=max(220, int((main_w - main_inset_x * 2) / escala * 0.56) - 44))
            self._cal_rec_lbl_dica.configure(wraplength=max(260, int((main_w - main_inset_x * 2) / escala) - 68))
            self._cal_card_principal.update_idletasks()
            req_main_h = max(int(360 * escala), self._cal_card_principal.winfo_reqheight())
            stage_h = max(req_main_h + main_inset_y * 2, min(int(480 * escala), h_disp - y_stage - int(22 * escala)))

            canvas._cal_main_size = (main_w, stage_h)
            canvas._cal_preview_size = (prev_w, stage_h)

            canvas.coords(canvas._cal_main_bg_item, pad_x, y_stage)
            canvas.coords(win_main, pad_x + main_inset_x, y_stage + main_inset_y)
            canvas.itemconfigure(
                win_main,
                width=max(360, main_w - main_inset_x * 2),
                height=max(260, stage_h - main_inset_y * 2),
            )
            canvas.coords(canvas._cal_prev_item, pad_x + main_w + gap_stage, y_stage)

            if atualizar_midia:
                self._atualizar_conteudo_mes_calendario()

            max_bottom = y_stage + stage_h + int(22 * escala)
            canvas.configure(scrollregion=(0, 0, w_vis, max(h_disp, max_bottom)))
            _sync_bg_y()

        def _atualizar_bg_calendario(w_vis: int, h_vis: int):
            w_vis = max(320, int(w_vis))
            h_vis = max(240, int(h_vis))
            if canvas._bg_size != (w_vis, h_vis):
                novo_bg = obter_fundo_degrade_inicio(w_vis, h_vis, modo=modo)
                canvas._bg_photo = ImageTk.PhotoImage(novo_bg)
                canvas._bg_size = (w_vis, h_vis)
                canvas.itemconfigure(bg_item, image=canvas._bg_photo)
            _reposicionar_calendario(w_vis, h_vis, atualizar_midia=True)

        def _ao_redim_calendario(event):
            _reposicionar_calendario(event.width, event.height, atualizar_midia=False)
            if canvas._bg_resize_job is not None:
                canvas.after_cancel(canvas._bg_resize_job)
            canvas._bg_resize_job = canvas.after(
                60, lambda w=event.width, h=event.height: _atualizar_bg_calendario(w, h)
            )

        self._cal_canvas = canvas
        canvas.bind("<Configure>", _ao_redim_calendario)

        if not getattr(self, "_cal_keys_bound", False):
            self._cal_keys_bound = True
            self.bind("<Left>", lambda _e: self.aba_atual == "calendario" and self._selecionar_mes_calendario(((self._cal_mes_selecionado - 2) % 12) + 1), add="+")
            self.bind("<Right>", lambda _e: self.aba_atual == "calendario" and self._selecionar_mes_calendario((self._cal_mes_selecionado % 12) + 1), add="+")

        self._atualizar_conteudo_mes_calendario()
        _reposicionar_calendario(win_w, win_h, atualizar_midia=True)

    def _selecionar_mes_calendario(self, mes: int):
        """Alterna o mês exibido em foco mantendo widgets em memória sem reconstruir a tela."""
        mes = max(1, min(12, int(mes)))
        if mes == getattr(self, "_cal_mes_selecionado", None):
            return
        self._cal_mes_selecionado = mes
        for m, btn in getattr(self, "_cal_nav_botoes", {}).items():
            self._atualizar_botao_degrade(btn, estilo="primary" if m == mes else "glass")
        self._atualizar_conteudo_mes_calendario()

    def _atualizar_conteudo_mes_calendario(self):
        """Atualiza o card principal glass e a prévia desfocada RGBA do mês seguinte."""
        canvas = getattr(self, "_cal_canvas", None)
        if canvas is None or not canvas.winfo_exists():
            return
        if not hasattr(self, "_cal_card_principal") or not self._cal_card_principal.winfo_exists():
            return

        m = int(getattr(self, "_cal_mes_selecionado", datetime.now().month))
        prox = (m % 12) + 1
        modo = getattr(canvas, "_modo", self._modo_atual())
        escala = float(getattr(canvas, "_escala", 1.0))
        eh_atual = m == datetime.now().month

        temporada_por_mes = {
            1: ("cal_temp_chuva", ("#E0F2FE", "#0C4A6E"), ("#0369A1", "#38BDF8"), "🌧️"),
            2: ("cal_temp_chuva", ("#E0F2FE", "#0C4A6E"), ("#0369A1", "#38BDF8"), "🌧️"),
            3: ("cal_temp_chuva", ("#E0F2FE", "#0C4A6E"), ("#0369A1", "#38BDF8"), "🌧️"),
            4: ("cal_temp_chuva", ("#E0F2FE", "#0C4A6E"), ("#0369A1", "#38BDF8"), "🌧️"),
            5: ("cal_temp_transicao", ("#FEF3C7", "#3B2506"), ("#B45309", "#FBBF24"), "⛅"),
            6: ("cal_temp_transicao", ("#FEF3C7", "#3B2506"), ("#B45309", "#FBBF24"), "⛅"),
            7: ("cal_temp_verao", ("#DCFCE7", "#064E3B"), ("#15803D", "#34D399"), "☀️"),
            8: ("cal_temp_verao", ("#DCFCE7", "#064E3B"), ("#15803D", "#34D399"), "☀️"),
            9: ("cal_temp_verao", ("#DCFCE7", "#064E3B"), ("#15803D", "#34D399"), "☀️"),
            10: ("cal_temp_cirio", ("#FFEDD5", "#431407"), ("#C2410C", "#FB923C"), "🕯️"),
            11: ("cal_temp_transicao", ("#FEF3C7", "#3B2506"), ("#B45309", "#FBBF24"), "⛅"),
            12: ("cal_temp_transicao", ("#FEF3C7", "#3B2506"), ("#B45309", "#FBBF24"), "⛅"),
        }

        main_w, stage_h = getattr(canvas, "_cal_main_size", (int(860 * escala), int(400 * escala)))
        main_state = (main_w, stage_h, eh_atual, modo)
        if getattr(canvas, "_cal_main_bg_state", None) != main_state:
            main_bg = obter_pil_painel_glass(
                main_w,
                stage_h,
                raio=int(20 * escala),
                hover=eh_atual,
                modo=modo,
                cor_borda_hover="#F97316",
            )
            canvas._cal_main_bg_photo = ImageTk.PhotoImage(main_bg)
            canvas._cal_main_bg_state = main_state
            canvas.itemconfigure(canvas._cal_main_bg_item, image=canvas._cal_main_bg_photo)

        nome_mes_upper = t(f"cal_mes_{m}").upper()
        pill_w = max(136, min(192, int(len(nome_mes_upper) * 11.5 + 44)))
        img_pill = obter_ctk_botao_degrade(
            nome_mes_upper,
            pill_w,
            36,
            estilo="primary",
            hover=False,
            modo=modo,
            raio=18,
        )
        self._cal_lbl_pill.configure(image=img_pill)

        temp_key, badge_bg, badge_fg, icone_temp = temporada_por_mes[m]
        self._cal_badge_temp.configure(fg_color=badge_bg)
        self._cal_lbl_temp.configure(text=f"{icone_temp} {t(temp_key)}", text_color=badge_fg)

        if eh_atual:
            self._cal_badge_atual.pack(side="left", padx=(8, 0))
        else:
            self._cal_badge_atual.pack_forget()

        self._cal_lbl_desc.configure(text=t(f"cal_desc_{m}"))
        self._cal_lbl_contador.configure(text=f"{m:02d} / 12")

        # Atualiza recomendação inteligente e tendência de preços baseada no banco
        rec = obter_recomendacao_mes(m)
        estilos_rec = {
            "alta": (("#FFEDD5", "#431407"), ("#C2410C", "#FB923C"), ("#FDBA74", "#7C2D12")),
            "moderado": (("#E0F2FE", "#0C4A6E"), ("#0369A1", "#38BDF8"), ("#BAE6FD", "#1E3A5F")),
            "economia": (("#DCFCE7", "#064E3B"), ("#15803D", "#34D399"), ("#86EFAC", "#065F46")),
        }
        rec_bg, rec_fg, rec_bd = estilos_rec.get(rec["nivel"], estilos_rec["moderado"])
        self._cal_rec_box.configure(border_color=rec_bd)
        self._cal_rec_badge.configure(fg_color=rec_bg)
        self._cal_rec_lbl_badge.configure(
            text=f"{rec['icone']} {t(rec['badge_key'], var=rec['variacao_fmt'])}",
            text_color=rec_fg,
        )
        self._cal_rec_lbl_dica.configure(
            text=t(rec["dica_key"], local=rec["top_local"], var=rec["variacao_fmt"])
        )

        img_ico_3d = obter_icone_calendario_3d(f"mes_{m:02d}.png", 210, 210)
        if img_ico_3d is not None:
            self._cal_lbl_ico.configure(image=img_ico_3d)

        pw, ph = getattr(canvas, "_cal_preview_size", (int(260 * escala), int(400 * escala)))
        nome_prox = t(f"cal_mes_{prox}")
        hint_txt = f"{t('cal_proximo_prefixo')} {nome_prox} →"
        prev_state = (prox, pw, ph, modo, hint_txt)
        if getattr(canvas, "_cal_prev_state", None) != prev_state:
            pil_prev = obter_pil_preview_proximo_mes(
                prox,
                nome_prox,
                t(f"cal_desc_{prox}"),
                pw,
                ph,
                modo=modo,
                hint_txt=hint_txt,
            )
            canvas._cal_prev_photo = ImageTk.PhotoImage(pil_prev)
            canvas._cal_prev_state = prev_state
            canvas.itemconfigure(canvas._cal_prev_item, image=canvas._cal_prev_photo)

    # ==================================================================
    # 7. Helper Geral de Alternância de Roteiro (compatível com i18n)
    # ==================================================================
    def alternar_roteiro_btn(
        self,
        local: Dict[str, Any],
        botao: Optional[ctk.CTkButton] = None,
        estilo: str = "card",
    ):
        """Adiciona ou remove do roteiro de forma reativa com feedback multilíngue e degradê."""
        presente = self._no_roteiro(local)
        if presente:
            self.roteiro = remover(self.roteiro, local["id"], usuario_id=self.usuario_id)
            self._toast(t("toast_rem_roteiro", nome=local["nome"]))
            if botao:
                if getattr(botao, "_deg_cfg", None) is not None:
                    if estilo == "fav":
                        self._atualizar_botao_degrade(botao, texto=t("btn_salvar_fav"), estilo="glass")
                    elif estilo == "detalhe":
                        self._atualizar_botao_degrade(botao, texto=t("detalhes_add_roteiro"), estilo="primary")
                    else:
                        self._atualizar_botao_degrade(botao, texto=t("btn_add_roteiro"), estilo="primary")
                else:
                    if estilo == "fav":
                        botao.configure(
                            text=t("btn_salvar_fav"),
                            fg_color=BTN_SECONDARY_BG,
                            hover_color=BTN_SECONDARY_HOVER,
                            text_color=BTN_SECONDARY_TEXT,
                        )
                    elif estilo == "detalhe":
                        botao.configure(
                            text=t("detalhes_add_roteiro"),
                            fg_color=PRIMARY_BTN,
                            hover_color=PRIMARY_HOVER,
                            text_color="#FFFFFF",
                        )
                    else:
                        botao.configure(
                            text=t("btn_add_roteiro"),
                            fg_color=PRIMARY_BTN,
                            hover_color=PRIMARY_HOVER,
                            text_color="#FFFFFF",
                        )
        else:
            self.roteiro = adicionar(self.roteiro, local, usuario_id=self.usuario_id)
            self._toast(t("toast_add_roteiro", nome=local["nome"]), cor_bg=TERTIARY_CONTAINER)
            if botao:
                if getattr(botao, "_deg_cfg", None) is not None:
                    if estilo == "fav":
                        self._atualizar_botao_degrade(botao, texto=t("btn_salvo_roteiro"), estilo="success")
                    elif estilo == "detalhe":
                        self._atualizar_botao_degrade(botao, texto=t("detalhes_salvo_roteiro"), estilo="success")
                    else:
                        self._atualizar_botao_degrade(botao, texto=t("btn_no_roteiro"), estilo="success")
                else:
                    if estilo == "fav":
                        botao.configure(
                            text=t("btn_salvo_roteiro"),
                            fg_color=TERTIARY_FIXED,
                            hover_color=SECONDARY_FIXED,
                            text_color=ON_TERTIARY_FIXED,
                        )
                    elif estilo == "detalhe":
                        botao.configure(
                            text=t("detalhes_salvo_roteiro"),
                            fg_color=TERTIARY_CONTAINER,
                            hover_color=TERTIARY,
                            text_color="#FFFFFF",
                        )
                    else:
                        botao.configure(
                            text=t("btn_no_roteiro"),
                            fg_color=TERTIARY_CONTAINER,
                            hover_color=TERTIARY,
                            text_color="#FFFFFF",
                        )

        if hasattr(self, "btn_salvos_pill"):
            self.btn_salvos_pill.configure(text=t("btn_salvos_nav", n=len(self.roteiro)))
        self._invalidar_cache_telas()


if __name__ == "__main__":
    app = BelemNaMaoApp()
    app.mainloop()
