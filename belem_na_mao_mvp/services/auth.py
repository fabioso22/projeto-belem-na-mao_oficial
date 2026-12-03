"""
Módulo de Autenticação e Telas de Login e Cadastro do BelémNaMão
Interface moderna, limpa e profissional com layout split-panel e suporte a demonstração rápida.
"""
import tkinter as tk
from pathlib import Path
from typing import Any, Callable, Dict, Optional

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageTk

from services.database import autenticar_usuario, cadastrar_usuario, inicializar_banco
from services.i18n import IDIOMAS_DISPONIVEIS, ROTULOS_IDIOMA, get_idioma, set_idioma, t
from views.theme import (
    AMBER,
    BG,
    BTN_SECONDARY_BG,
    BTN_SECONDARY_BORDER,
    BTN_SECONDARY_HOVER,
    BTN_SECONDARY_TEXT,
    ERROR,
    LINE,
    LINE_LIGHT,
    PANEL,
    PANEL_SUBTLE,
    PRIMARY,
    PRIMARY_BTN,
    PRIMARY_CONTAINER,
    PRIMARY_HOVER,
    PRIMARY_SOFT,
    SECONDARY,
    SECONDARY_FIXED,
    SUCCESS,
    TERTIARY_CONTAINER,
    TERTIARY_FIXED,
    ON_TERTIARY_FIXED,
    TEXT,
    TEXT_BRAND,
    TEXT_LIGHT,
    TEXT_MUTED,
    TEXT_TITLE,
    aplicar_icone_janela,
    fonte,
    obter_ctk_botao_degrade,
    obter_fundo_degrade_inicio,
    registrar_fontes,
)


_CACHE_MAPA_LOGIN_RAW: Optional[Image.Image] = None
_CACHE_MAPA_LOGIN_DECO: Dict[tuple, Image.Image] = {}


def obter_caminho_imagem_login() -> Path:
    """Busca a foto de alta resolução de Belém para o painel de showcase."""
    diretorio_script = Path(__file__).resolve().parent
    pasta_assets = diretorio_script.parent / "assets" / "images"

    candidatos = [
        pasta_assets / "login_showcase.jpg",
        pasta_assets / "imagem_login.jpg",
        pasta_assets / "imagem_login.png",
    ]
    for c in candidatos:
        if c.is_file():
            return c
    return pasta_assets / "login_showcase.jpg"


def obter_caminho_mapa_login() -> Optional[Path]:
    """Localiza a ilustração do Mapa de Belém com Pin Luminoso em assets."""
    pasta_assets = Path(__file__).resolve().parent.parent / "assets"
    for candidato in (
        pasta_assets / "images" / "Mapa de Belém com Pin Luminoso.png",
        pasta_assets / "Mapa de Belém com Pin Luminoso.png",
    ):
        if candidato.is_file():
            return candidato
    return None


def _smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _preparar_mapa_login_rgba(largura_alvo: int, modo: str = "dark") -> Optional[Image.Image]:
    """
    Recorta as bordas externas da ilustração do mapa e aplica máscara de desvanecimento
    suave nas 4 laterais para integração orgânica ao degradê da tela de login.
    """
    global _CACHE_MAPA_LOGIN_RAW
    largura_alvo = max(160, int(largura_alvo))
    modo_norm = "light" if str(modo).lower() == "light" else "dark"
    chave = (largura_alvo, modo_norm)
    if chave in _CACHE_MAPA_LOGIN_DECO:
        return _CACHE_MAPA_LOGIN_DECO[chave]

    if _CACHE_MAPA_LOGIN_RAW is None:
        caminho = obter_caminho_mapa_login()
        if caminho is None:
            return None
        try:
            with Image.open(caminho) as raw:
                rgba = raw.convert("RGBA")
            w, h = rgba.size
            _CACHE_MAPA_LOGIN_RAW = rgba.crop(
                (int(w * 0.25), int(h * 0.04), int(w * 0.88), int(h * 0.96))
            )
        except Exception:
            return None

    base = _CACHE_MAPA_LOGIN_RAW
    altura_alvo = max(90, int(round(base.height * (largura_alvo / float(base.width)))))
    img = base.resize((largura_alvo, altura_alvo), Image.Resampling.LANCZOS)

    fade_left = max(1.0, largura_alvo * 0.28)
    fade_right = max(1.0, largura_alvo * 0.14)
    fade_top = max(1.0, altura_alvo * 0.26)
    fade_bottom = max(1.0, altura_alvo * 0.12)
    opacidade_max = 0.92 if modo_norm == "dark" else 0.78

    wx = [
        min(_smoothstep(x / fade_left), _smoothstep((largura_alvo - 1 - x) / fade_right))
        for x in range(largura_alvo)
    ]
    wy = [
        min(_smoothstep(y / fade_top), _smoothstep((altura_alvo - 1 - y) / fade_bottom))
        for y in range(altura_alvo)
    ]

    dados_alpha = [
        int(round(255.0 * opacidade_max * row_w * col_w))
        for row_w in wy
        for col_w in wx
    ]
    mascara = Image.new("L", (largura_alvo, altura_alvo))
    mascara.putdata(dados_alpha)
    img.putalpha(mascara)

    if len(_CACHE_MAPA_LOGIN_DECO) >= 12:
        _CACHE_MAPA_LOGIN_DECO.clear()
    _CACHE_MAPA_LOGIN_DECO[chave] = img
    return img


# ======================================================================
# Janela Modal de Cadastro
# ======================================================================
class JanelaCadastro(ctk.CTkToplevel):
    def __init__(self, parent, on_cadastro_sucesso: Optional[Callable[[str], None]] = None):
        super().__init__(parent)
        self.on_cadastro_sucesso = on_cadastro_sucesso
        self.title(t("cad_window_title"))
        self.geometry("440x650")
        self.minsize(400, 580)
        self.configure(fg_color=BG)
        aplicar_icone_janela(self)
        self.transient(parent)
        self.grab_set()

        self._criar_ui()
        self._centralizar()

    def _centralizar(self):
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = max(0, (sw - w) // 2)
        y = max(0, (sh - h) // 2)
        self.geometry(f"+{x}+{y}")

    def _criar_ui(self):
        container = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=12, border_width=1, border_color=LINE)
        container.pack(fill="both", expand=True, padx=20, pady=20)

        rolagem = ctk.CTkScrollableFrame(container, fg_color="transparent", corner_radius=0)
        rolagem.pack(fill="both", expand=True, padx=16, pady=16)

        # Cabeçalho
        ctk.CTkLabel(rolagem, text=t("cad_titulo"), font=fonte(22, "bold"), text_color=TEXT_TITLE).pack(
            anchor="w", pady=(8, 2)
        )
        ctk.CTkLabel(
            rolagem,
            text=t("cad_subtitulo"),
            font=fonte(12),
            text_color=TEXT_MUTED,
            wraplength=340,
            justify="left",
        ).pack(anchor="w", pady=(0, 12))

        self.lbl_msg = ctk.CTkLabel(rolagem, text="", font=fonte(12, "bold"), wraplength=340)
        self.lbl_msg.pack(fill="x", pady=(0, 6))

        self.entry_nome = self._campo(rolagem, t("cad_nome"), t("cad_nome_ph"))
        self.entry_usuario = self._campo(rolagem, t("cad_usuario"), t("cad_usuario_ph"))
        self.entry_email = self._campo(rolagem, t("cad_email"), t("cad_email_ph"))
        self.entry_senha = self._campo(rolagem, t("cad_senha"), t("cad_senha_ph"), mostrar="•")
        self.entry_confirma = self._campo(rolagem, t("cad_confirma"), t("cad_confirma_ph"), mostrar="•")

        btn_cadastrar = ctk.CTkButton(
            rolagem,
            text=t("cad_btn_criar"),
            height=44,
            corner_radius=8,
            fg_color=PRIMARY_BTN,
            hover_color=PRIMARY_HOVER,
            text_color="#FFFFFF",
            font=fonte(14, "bold"),
            command=self._salvar_cadastro,
        )
        btn_cadastrar.pack(fill="x", pady=(18, 8))

        ctk.CTkButton(
            rolagem,
            text=t("cad_btn_voltar"),
            height=36,
            corner_radius=8,
            fg_color=BTN_SECONDARY_BG,
            border_width=1,
            border_color=BTN_SECONDARY_BORDER,
            text_color=BTN_SECONDARY_TEXT,
            hover_color=BTN_SECONDARY_HOVER,
            font=fonte(13, "bold"),
            command=self.destroy,
        ).pack(fill="x", pady=(0, 10))

    def _campo(self, master, rotulo, placeholder="", mostrar=None):
        ctk.CTkLabel(master, text=rotulo, font=fonte(12, "bold"), text_color=TEXT_TITLE).pack(
            anchor="w", padx=4, pady=(8, 3)
        )
        entry = ctk.CTkEntry(
            master,
            height=42,
            corner_radius=8,
            fg_color=PANEL_SUBTLE,
            border_width=1,
            border_color=LINE,
            text_color=TEXT,
            placeholder_text=placeholder,
            placeholder_text_color=TEXT_LIGHT,
            font=fonte(13),
            show=mostrar or "",
        )
        entry.pack(fill="x")
        entry.bind("<FocusIn>", lambda _e: entry.configure(border_color=PRIMARY_BTN, fg_color=PANEL))
        entry.bind("<FocusOut>", lambda _e: entry.configure(border_color=LINE, fg_color=PANEL_SUBTLE))
        return entry

    def _salvar_cadastro(self):
        nome = self.entry_nome.get().strip()
        usuario = self.entry_usuario.get().strip()
        email = self.entry_email.get().strip()
        senha = self.entry_senha.get()
        confirma = self.entry_confirma.get()

        if not nome or not usuario or not senha:
            self.lbl_msg.configure(text=t("cad_erro_campos"), text_color=ERROR)
            return

        if len(senha) < 4:
            self.lbl_msg.configure(text=t("cad_erro_senha_curta"), text_color=ERROR)
            return

        if senha != confirma:
            self.lbl_msg.configure(text=t("cad_erro_confirma"), text_color=ERROR)
            return

        sucesso, msg = cadastrar_usuario(nome, usuario, email, senha)
        if sucesso:
            if self.on_cadastro_sucesso:
                self.on_cadastro_sucesso(usuario)
            self.destroy()
        else:
            self.lbl_msg.configure(text=msg, text_color=ERROR)


# ======================================================================
# Janela de Login Principal (Split-Screen Moderno)
# ======================================================================
class JanelaLogin(ctk.CTk):
    LARGURA = 1060
    ALTURA = 740

    def __init__(
        self,
        on_login_success: Optional[Callable[[Dict[str, Any]], None]] = None,
        on_admin_login: Optional[Callable[[Dict[str, Any]], None]] = None,
    ):
        super().__init__()
        self.on_login_success = on_login_success
        self.on_admin_login = on_admin_login
        self.title(t("login_window_title"))
        self.geometry(f"{self.LARGURA}x{self.ALTURA}")
        self.minsize(860, 660)
        self.configure(fg_color=BG)
        registrar_fontes()
        aplicar_icone_janela(self)

        self._bg_resize_job = None

        # Garante inicialização do banco ao abrir sem travar em caso de falha de rede
        try:
            inicializar_banco()
        except Exception as e:
            print(f"[Aviso] Falha ao inicializar banco: {e}")

        self._centralizar()
        self._configurar_grid()
        self._criar_painel_login()

        self.bind("<Return>", lambda _e: self.fazer_login())
        self.after(150, self._focar_usuario)

    def _focar_usuario(self):
        if self.winfo_exists() and hasattr(self, "entry_user") and self.entry_user.winfo_exists():
            self.entry_user.focus_set()

    def _alterar_idioma_login(self, codigo: str):
        """Alterna o idioma da tela de login em tempo real preservando campos digitados."""
        if get_idioma() == codigo:
            return
        usuario_digitado = self.entry_user.get() if hasattr(self, "entry_user") else ""
        senha_digitada = self.entry_pass.get() if hasattr(self, "entry_pass") else ""
        if getattr(self, "_bg_resize_job", None) is not None and hasattr(self, "_canvas_fundo"):
            try:
                self._canvas_fundo.after_cancel(self._bg_resize_job)
            except Exception:
                pass
            self._bg_resize_job = None
        set_idioma(codigo)
        self.title(t("login_window_title"))
        for w in self.winfo_children():
            w.destroy()
        self._criar_painel_login()
        if usuario_digitado:
            self.entry_user.insert(0, usuario_digitado)
        if senha_digitada:
            self.entry_pass.insert(0, senha_digitada)

    def _centralizar(self):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = max(0, (sw - self.LARGURA) // 2)
        y = max(0, (sh - self.ALTURA) // 2)
        self.geometry(f"{self.LARGURA}x{self.ALTURA}+{x}+{y}")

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
        """Atualiza texto, estilo, dimensões ou tema de um botão em degradê mantendo eventos de hover."""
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

    def _aplicar_fundo_canvas(self, w: int, h: int, forcar: bool = False):
        """Desenha o fundo em degradê ambiente e compõe a arte do Mapa de Belém no canto inferior direito."""
        if not hasattr(self, "_canvas_fundo") or not self._canvas_fundo.winfo_exists():
            return
        w_vis = max(320, int(w))
        h_vis = max(240, int(h))
        modo = self._modo_atual()
        if not forcar and self._bg_size == (w_vis, h_vis) and self._bg_modo == modo:
            return
        bg_pil = obter_fundo_degrade_inicio(w_vis, h_vis, modo=modo).convert("RGBA")

        deco_w = max(230, min(430, int(w_vis * 0.27)))
        mapa_rgba = _preparar_mapa_login_rgba(deco_w, modo=modo)
        if mapa_rgba is not None:
            dest_x = max(0, w_vis - mapa_rgba.width - int(w_vis * 0.012))
            dest_y = max(0, h_vis - mapa_rgba.height - int(h_vis * 0.015))
            bg_pil.alpha_composite(mapa_rgba, dest=(dest_x, dest_y))

        self._bg_photo = ImageTk.PhotoImage(bg_pil.convert("RGB"))
        self._bg_size = (w_vis, h_vis)
        self._bg_modo = modo
        if self._bg_item is None:
            self._bg_item = self._canvas_fundo.create_image(0, 0, anchor="nw", image=self._bg_photo)
        else:
            self._canvas_fundo.itemconfigure(self._bg_item, image=self._bg_photo)
        self._canvas_fundo.tag_lower(self._bg_item)

    def _ao_redimensionar_fundo(self, event):
        """Ajusta largura do card, largura dos botões principais e redesenha o degradê ao redimensionar."""
        if not hasattr(self, "_canvas_fundo") or not self._canvas_fundo.winfo_exists():
            return
        if event.width > 100 and hasattr(self, "_card_login") and self._card_login.winfo_exists():
            nova_largura = max(540, min(700, int(event.width * 0.45)))
            if nova_largura != self._card_largura_atual:
                self._card_largura_atual = nova_largura
                self._card_login.configure(width=nova_largura)
                largura_interna = nova_largura - 88
                if hasattr(self, "_card_spacer") and self._card_spacer.winfo_exists():
                    self._card_spacer.configure(width=largura_interna)
                if hasattr(self, "btn_login"):
                    self._atualizar_botao_degrade(self.btn_login, largura=largura_interna)
                if hasattr(self, "btn_convidado"):
                    self._atualizar_botao_degrade(self.btn_convidado, largura=largura_interna)

        if self._bg_resize_job is not None:
            try:
                self._canvas_fundo.after_cancel(self._bg_resize_job)
            except Exception:
                pass
        self._bg_resize_job = self._canvas_fundo.after(
            50, lambda w=event.width, h=event.height: self._aplicar_fundo_canvas(w, h)
        )

    def _alternar_modo_escuro_login(self):
        """Alterna o tema entre Claro e Escuro na tela de login."""
        modo_atual = self._modo_atual()
        if modo_atual == "dark":
            ctk.set_appearance_mode("light")
        else:
            ctk.set_appearance_mode("dark")

        novo_modo = self._modo_atual()
        bg_fallback = "#F8FAFC" if novo_modo == "light" else "#070b14"
        if hasattr(self, "_canvas_fundo") and self._canvas_fundo.winfo_exists():
            self._canvas_fundo.configure(bg=bg_fallback)
            w = self._canvas_fundo.winfo_width() or self.winfo_width() or self.LARGURA
            h = self._canvas_fundo.winfo_height() or self.winfo_height() or self.ALTURA
            self._aplicar_fundo_canvas(w, h, forcar=True)

        if hasattr(self, "btn_emblema_login"):
            self._atualizar_botao_degrade(self.btn_emblema_login)
        if hasattr(self, "btn_tema_login"):
            self._atualizar_botao_degrade(self.btn_tema_login, texto="☀️" if novo_modo == "dark" else "🌙")
        if hasattr(self, "lang_botoes_login"):
            idioma_atual = get_idioma()
            for codigo, btn in self.lang_botoes_login.items():
                self._atualizar_botao_degrade(btn, estilo="primary" if codigo == idioma_atual else "glass")
        if hasattr(self, "btn_preencher_demo"):
            self._atualizar_botao_degrade(self.btn_preencher_demo)
        if hasattr(self, "btn_olho"):
            self._atualizar_botao_degrade(self.btn_olho)
        if hasattr(self, "btn_login"):
            self._atualizar_botao_degrade(self.btn_login)
        if hasattr(self, "btn_convidado"):
            self._atualizar_botao_degrade(self.btn_convidado)

    def _configurar_grid(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

    # ------------------------------------------------------------------
    # Card Centralizado de Autenticação (Fundo e Botões Padrão do App)
    # ------------------------------------------------------------------
    def _criar_painel_login(self):
        modo = self._modo_atual()
        bg_fallback = "#F8FAFC" if modo == "light" else "#070b14"
        self._canvas_fundo = tk.Canvas(self, highlightthickness=0, bd=0, bg=bg_fallback)
        self._canvas_fundo.grid(row=0, column=0, sticky="nsew")
        self._bg_photo = None
        self._bg_item = None
        self._bg_size = (0, 0)
        self._bg_modo = modo
        self._bg_resize_job = None

        w_ini = max(960, self.winfo_width() or self.LARGURA)
        h_ini = max(620, self.winfo_height() or self.ALTURA)
        self._aplicar_fundo_canvas(w_ini, h_ini, forcar=True)

        self._card_largura_atual = max(540, min(700, int(w_ini * 0.45)))
        largura_interna = self._card_largura_atual - 88
        self._card_login = ctk.CTkFrame(
            self._canvas_fundo,
            width=self._card_largura_atual,
            bg_color=("#EEF3FA", "#0f192b"),
            fg_color=PANEL,
            corner_radius=18,
            border_width=1,
            border_color=LINE,
        )
        self._card_login.place(relx=0.5, rely=0.5, anchor="center")
        self._canvas_fundo.bind("<Configure>", self._ao_redimensionar_fundo)

        conteudo = ctk.CTkFrame(self._card_login, fg_color="transparent")
        conteudo.pack(fill="both", expand=True, padx=44, pady=18)

        # Garante largura mínima responsiva do card sem fixar altura manualmente
        self._card_spacer = ctk.CTkFrame(
            conteudo,
            width=largura_interna,
            height=0,
            fg_color="transparent",
        )
        self._card_spacer.pack(fill="x")

        # 1. Top Bar com Logo + Botão Tema
        topo = ctk.CTkFrame(conteudo, fg_color="transparent")
        topo.pack(fill="x", pady=(0, 10))

        logo_frame = ctk.CTkFrame(topo, fg_color="transparent")
        logo_frame.pack(side="left")

        self.btn_emblema_login = self._criar_botao_degrade(
            logo_frame,
            "__logo_belem__",
            42,
            42,
            estilo="primary",
            raio=11,
            command=None,
        )
        self.btn_emblema_login.pack(side="left", padx=(0, 10))

        txt_logo = ctk.CTkFrame(logo_frame, fg_color="transparent")
        txt_logo.pack(side="left")
        ctk.CTkLabel(txt_logo, text="Belém", font=fonte(22, "bold"), text_color=TEXT_TITLE).pack(side="left")
        ctk.CTkLabel(txt_logo, text="NaMão", font=fonte(22, "bold"), text_color=SECONDARY).pack(side="left")

        texto_tema = "☀️" if modo == "dark" else "🌙"
        self.btn_tema_login = self._criar_botao_degrade(
            topo,
            texto_tema,
            40,
            36,
            estilo="glass",
            raio=10,
            command=self._alternar_modo_escuro_login,
        )
        self.btn_tema_login.pack(side="right")

        # Barra discreta de Idiomas (PT-BR / EN / ES)
        barra_lang = ctk.CTkFrame(conteudo, fg_color="transparent")
        barra_lang.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(
            barra_lang,
            text=f"🌐 {t('idioma_label')}",
            font=fonte(11, "bold"),
            text_color=TEXT_MUTED,
        ).pack(side="left", padx=(0, 6))
        self.lang_botoes_login: Dict[str, ctk.CTkButton] = {}
        idioma_atual = get_idioma()
        for codigo in IDIOMAS_DISPONIVEIS:
            ativo = codigo == idioma_atual
            btn_lang = self._criar_botao_degrade(
                barra_lang,
                ROTULOS_IDIOMA[codigo],
                56,
                28,
                estilo="primary" if ativo else "glass",
                raio=6,
                command=lambda c=codigo: self._alterar_idioma_login(c),
            )
            btn_lang.pack(side="left", padx=3)
            self.lang_botoes_login[codigo] = btn_lang

        # 2. Título de Boas-Vindas (limpo, sem subtítulo)
        ctk.CTkLabel(
            conteudo,
            text=t("login_boas_vindas"),
            font=fonte(28, "bold"),
            text_color=TEXT_TITLE,
            justify="left",
            anchor="w",
        ).pack(fill="x", pady=(0, 10))

        # 3. Card Interativo de Credenciais Demo
        demo_card = ctk.CTkFrame(conteudo, fg_color=PANEL_SUBTLE, corner_radius=10, border_width=1, border_color=LINE)
        demo_card.pack(fill="x", pady=(0, 10))

        demo_inner = ctk.CTkFrame(demo_card, fg_color="transparent")
        demo_inner.pack(fill="x", padx=16, pady=8)

        ctk.CTkLabel(
            demo_inner,
            text=t("login_demo_label"),
            font=fonte(12, "bold"),
            text_color=TEXT_BRAND,
        ).pack(side="left", padx=(0, 6))

        ctk.CTkLabel(
            demo_inner,
            text="turista / 123456  |  Admin: admin",
            font=fonte(12),
            text_color=TEXT_MUTED,
        ).pack(side="left")

        self.btn_preencher_demo = self._criar_botao_degrade(
            demo_inner,
            t("login_btn_preencher"),
            92,
            30,
            estilo="glass",
            raio=8,
            command=self._preencher_credenciais_demo,
        )
        self.btn_preencher_demo.pack(side="right")

        # Feedback de erro ou sucesso
        self.lbl_feedback = ctk.CTkLabel(
            conteudo,
            text="",
            height=16,
            font=fonte(12, "bold"),
            text_color=ERROR,
            wraplength=500,
            justify="left",
            anchor="w",
        )
        self.lbl_feedback.pack(fill="x", pady=(0, 2))

        # 4. Campos do Formulário
        ctk.CTkLabel(conteudo, text=t("login_user_label"), font=fonte(12, "bold"), text_color=TEXT_TITLE).pack(
            anchor="w", padx=2, pady=(4, 4)
        )
        self.entry_user = ctk.CTkEntry(
            conteudo,
            height=44,
            corner_radius=10,
            fg_color=PANEL_SUBTLE,
            border_width=1,
            border_color=LINE,
            text_color=TEXT,
            placeholder_text=t("login_user_placeholder"),
            placeholder_text_color=TEXT_LIGHT,
            font=fonte(14),
        )
        self.entry_user.pack(fill="x", pady=(0, 8))
        self.entry_user.bind("<FocusIn>", lambda _e: self.entry_user.configure(border_color=PRIMARY_BTN, fg_color=PANEL))
        self.entry_user.bind("<FocusOut>", lambda _e: self.entry_user.configure(border_color=LINE, fg_color=PANEL_SUBTLE))

        ctk.CTkLabel(conteudo, text=t("login_pass_label"), font=fonte(12, "bold"), text_color=TEXT_TITLE).pack(
            anchor="w", padx=2, pady=(2, 4)
        )
        senha_container = ctk.CTkFrame(conteudo, fg_color="transparent")
        senha_container.pack(fill="x", pady=(0, 10))

        self.entry_pass = ctk.CTkEntry(
            senha_container,
            height=44,
            corner_radius=10,
            fg_color=PANEL_SUBTLE,
            border_width=1,
            border_color=LINE,
            text_color=TEXT,
            placeholder_text=t("login_pass_placeholder"),
            placeholder_text_color=TEXT_LIGHT,
            font=fonte(14),
            show="•",
        )
        self.entry_pass.pack(fill="x")
        self.entry_pass.bind("<FocusIn>", lambda _e: self.entry_pass.configure(border_color=PRIMARY_BTN, fg_color=PANEL))
        self.entry_pass.bind("<FocusOut>", lambda _e: self.entry_pass.configure(border_color=LINE, fg_color=PANEL_SUBTLE))

        # Botão Mostrar/Ocultar Senha (padrão degradê glass do app)
        self._senha_visivel = False
        self.btn_olho = self._criar_botao_degrade(
            self.entry_pass,
            t("login_mostrar"),
            72,
            30,
            estilo="glass",
            raio=8,
            command=self._alternar_senha,
        )
        self.btn_olho.place(relx=1.0, rely=0.5, x=-8, anchor="e")

        # Opção Lembrar de mim
        self.check_lembrar = ctk.CTkCheckBox(
            conteudo,
            text=t("login_lembrar"),
            font=fonte(13),
            text_color=TEXT_MUTED,
            fg_color=PRIMARY_BTN,
            hover_color=PRIMARY_HOVER,
            corner_radius=5,
            border_width=1,
            border_color=LINE,
        )
        self.check_lembrar.select()
        self.check_lembrar.pack(anchor="w", padx=2, pady=(0, 12))

        # Botão Principal de Login (padrão degradê primary do app)
        self.btn_login = self._criar_botao_degrade(
            conteudo,
            t("login_entrar"),
            largura_interna,
            46,
            estilo="primary",
            raio=10,
            command=self.fazer_login,
        )
        self.btn_login.pack(fill="x", pady=(0, 8))

        # Continuar como Convidado (padrão degradê glass do app)
        self.btn_convidado = self._criar_botao_degrade(
            conteudo,
            t("login_convidado"),
            largura_interna,
            42,
            estilo="glass",
            raio=10,
            command=self._login_visitante,
        )
        self.btn_convidado.pack(fill="x", pady=(0, 10))

        # Separador e Cadastro
        ctk.CTkFrame(conteudo, height=1, fg_color=LINE).pack(fill="x", pady=(0, 6))

        rodape = ctk.CTkFrame(conteudo, fg_color="transparent")
        rodape.pack(pady=2)
        ctk.CTkLabel(rodape, text=t("login_sem_conta"), text_color=TEXT_MUTED, font=fonte(13)).pack(side="left")
        ctk.CTkButton(
            rodape,
            text=t("login_cadastre_se"),
            fg_color="transparent",
            text_color=SECONDARY,
            hover_color=PANEL_SUBTLE,
            font=fonte(13, "bold"),
            width=92,
            cursor="hand2",
            command=self._abrir_cadastro,
        ).pack(side="left", padx=2)

        ctk.CTkLabel(
            conteudo,
            text=t("login_rodape"),
            font=fonte(11),
            text_color=TEXT_LIGHT,
        ).pack(pady=(4, 0))

    # ------------------------------------------------------------------
    # Interações
    # ------------------------------------------------------------------
    def _preencher_credenciais_demo(self):
        """Preenche automaticamente os dados de demonstração com feedback visual."""
        self.entry_user.delete(0, "end")
        self.entry_user.insert(0, "turista")
        self.entry_pass.delete(0, "end")
        self.entry_pass.insert(0, "123456")

        self._atualizar_botao_degrade(self.btn_preencher_demo, texto=t("login_btn_pronto"), estilo="success")
        self.lbl_feedback.configure(text=t("login_demo_msg"), text_color=SUCCESS)
        self.after(
            1600,
            lambda: (
                self.winfo_exists()
                and hasattr(self, "btn_preencher_demo")
                and self.btn_preencher_demo.winfo_exists()
                and self._atualizar_botao_degrade(
                    self.btn_preencher_demo,
                    texto=t("login_btn_preencher"),
                    estilo="glass",
                )
            ),
        )

    def _alternar_senha(self):
        self._senha_visivel = not self._senha_visivel
        self.entry_pass.configure(show="" if self._senha_visivel else "•")
        self._atualizar_botao_degrade(
            self.btn_olho,
            texto=t("login_ocultar") if self._senha_visivel else t("login_mostrar"),
        )

    def _abrir_cadastro(self):
        def apos_cadastro(novo_usuario: str):
            self.entry_user.delete(0, "end")
            self.entry_user.insert(0, novo_usuario)
            self.entry_pass.delete(0, "end")
            self.lbl_feedback.configure(
                text=t("login_cadastro_ok", user=novo_usuario),
                text_color=SUCCESS,
            )
            self.entry_pass.focus_set()

        JanelaCadastro(self, on_cadastro_sucesso=apos_cadastro)

    def _login_visitante(self):
        visitante = {"id": 1, "nome": "Visitante", "usuario": "visitante"}
        if self.on_login_success:
            self.destroy()
            try:
                self.on_login_success(visitante)
            except TypeError:
                self.on_login_success()

    def fazer_login(self):
        usuario = self.entry_user.get().strip()
        senha = self.entry_pass.get().strip()

        # Roteamento de Administrador (Painel DataInsight) pela senha "admin"
        if senha.lower() == "admin":
            admin_user = {
                "id": 0,
                "nome": "Administrador",
                "usuario": usuario or "admin",
                "is_admin": True,
            }
            self.destroy()
            if self.on_admin_login:
                try:
                    self.on_admin_login(admin_user)
                except TypeError:
                    self.on_admin_login()
            elif self.on_login_success:
                try:
                    self.on_login_success(admin_user)
                except TypeError:
                    self.on_login_success()
            return

        if not usuario or not senha:
            self.lbl_feedback.configure(
                text=t("login_erro_vazio"),
                text_color=ERROR,
            )
            return

        usuario_autenticado = autenticar_usuario(usuario, senha)
        if usuario_autenticado:
            if self.on_login_success:
                self.destroy()
                try:
                    self.on_login_success(usuario_autenticado)
                except TypeError:
                    self.on_login_success()
        else:
            self.lbl_feedback.configure(
                text=t("login_erro_invalido"),
                text_color=ERROR,
            )


if __name__ == "__main__":
    app = JanelaLogin()
    app.mainloop()
