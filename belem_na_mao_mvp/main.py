import ctypes
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
os.chdir(BASE_DIR)
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

try:
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("BelemNaMao.Desktop.3.0")
except Exception:
    pass

import customtkinter as ctk
from views.main_window import BelemNaMaoApp
from views.admin_window import PainelAdminApp
from views.theme import limpar_cache_imagens_tk, registrar_fontes
from services.auth import JanelaLogin


def iniciar_painel_admin(usuario=None):
    """Abre o Painel Admin (DataInsight: Pandas + Matplotlib) com retorno ao app ou login."""
    acao = {"destino": None}

    def ao_sair_admin():
        acao["destino"] = "login"
        admin_app.destroy()

    def ao_voltar_app():
        acao["destino"] = "turista"
        admin_app.destroy()

    admin_app = PainelAdminApp(usuario=usuario, on_logout=ao_sair_admin, on_voltar_app=ao_voltar_app)
    admin_app.mainloop()
    limpar_cache_imagens_tk()
    if acao["destino"] == "turista":
        u_app = {**(usuario or {"id": 1, "nome": "Visitante", "usuario": "visitante"}), "is_admin": False}
        return ("turista", u_app)
    if acao["destino"] == "login":
        return ("login", None)
    return (None, None)


def iniciar_dashboard(usuario=None):
    """Abre o dashboard do turista (ou roteia para admin) de forma sequencial sem mainloop aninhado."""
    if usuario and usuario.get("is_admin"):
        return iniciar_painel_admin(usuario)

    acao = {"destino": None}

    def ao_sair():
        acao["destino"] = "login"
        app.destroy()

    def ao_abrir_admin():
        acao["destino"] = "admin"
        app.destroy()

    app = BelemNaMaoApp(usuario=usuario, on_logout=ao_sair, on_open_admin=ao_abrir_admin)
    app.mainloop()
    limpar_cache_imagens_tk()
    if acao["destino"] == "admin":
        return ("admin", usuario)
    if acao["destino"] == "login":
        return ("login", None)
    return (None, None)


def main():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    registrar_fontes()

    destino = "login"
    usuario_atual = None

    while destino is not None:
        if destino == "login":
            proximo = {"destino": None, "usuario": None}

            def ao_logar(u=None):
                if u and u.get("is_admin"):
                    proximo["destino"] = "admin"
                else:
                    proximo["destino"] = "turista"
                proximo["usuario"] = u

            def ao_logar_admin(u=None):
                proximo["destino"] = "admin"
                proximo["usuario"] = u

            login_app = JanelaLogin(
                on_login_success=ao_logar,
                on_admin_login=ao_logar_admin,
            )
            login_app.mainloop()
            limpar_cache_imagens_tk()
            destino, usuario_atual = proximo["destino"], proximo["usuario"]
        elif destino == "admin":
            destino, usuario_atual = iniciar_painel_admin(usuario_atual)
        elif destino == "turista":
            destino, usuario_atual = iniciar_dashboard(usuario_atual)
        else:
            break


if __name__ == "__main__":
    main()
