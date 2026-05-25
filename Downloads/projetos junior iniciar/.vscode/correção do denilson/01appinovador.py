import customtkinter as ctk
import sqlite3
import hashlib
from datetime import date

# ══════════════════════════════════════════
#  BANCO DE DADOS
# ══════════════════════════════════════════

def iniciar_banco():
    conn = sqlite3.connect("nutrixfit.db")
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario  TEXT    NOT NULL UNIQUE,
            senha    TEXT    NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS registros (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario  TEXT    NOT NULL,
            peso     REAL    NOT NULL,
            data     TEXT    NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def hash_senha(senha):
    return hashlib.sha256(senha.encode()).hexdigest()

def cadastrar_usuario(usuario, senha):
    try:
        conn = sqlite3.connect("nutrixfit.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO usuarios (usuario, senha) VALUES (?, ?)",
                    (usuario, hash_senha(senha)))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False  # usuário já existe

def verificar_login(usuario, senha):
    conn = sqlite3.connect("nutrixfit.db")
    cur = conn.cursor()
    cur.execute("SELECT id FROM usuarios WHERE usuario=? AND senha=?",
                (usuario, hash_senha(senha)))
    resultado = cur.fetchone()
    conn.close()
    return resultado is not None

def salvar_peso(usuario, peso):
    conn = sqlite3.connect("nutrixfit.db")
    cur = conn.cursor()
    cur.execute("INSERT INTO registros (usuario, peso, data) VALUES (?, ?, ?)",
                (usuario, peso, str(date.today())))
    conn.commit()
    conn.close()

def buscar_historico(usuario):
    conn = sqlite3.connect("nutrixfit.db")
    cur = conn.cursor()
    cur.execute("SELECT peso, data FROM registros WHERE usuario=? ORDER BY id DESC LIMIT 10",
                (usuario,))
    rows = cur.fetchall()
    conn.close()
    return rows

# ══════════════════════════════════════════
#  APP
# ══════════════════════════════════════════

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("NutriXFit")
app.geometry("480x560")
app.resizable(False, False)

usuario_logado = None

# ── helpers ──────────────────────────────

def limpar_janela():
    for widget in app.winfo_children():
        widget.destroy()

def mensagem(label, texto, cor):
    label.configure(text=texto, text_color=cor)

# ══════════════════════════════════════════
#  TELA: LOGIN
# ══════════════════════════════════════════

def tela_login():
    limpar_janela()

    ctk.CTkLabel(app, text="NutriXFit", font=("Arial", 32, "bold")).pack(pady=(50, 4))
    ctk.CTkLabel(app, text="Controle de peso corporal", font=("Arial", 13),
                 text_color="gray").pack(pady=(0, 30))

    frame = ctk.CTkFrame(app, corner_radius=16)
    frame.pack(padx=40, fill="x")

    ctk.CTkLabel(frame, text="Usuário", anchor="w").pack(padx=20, pady=(20, 2), fill="x")
    campo_usuario = ctk.CTkEntry(frame, placeholder_text="Digite seu usuário", height=38)
    campo_usuario.pack(padx=20, fill="x")

    ctk.CTkLabel(frame, text="Senha", anchor="w").pack(padx=20, pady=(12, 2), fill="x")
    campo_senha = ctk.CTkEntry(frame, placeholder_text="Digite sua senha", show="*", height=38)
    campo_senha.pack(padx=20, fill="x")

    aviso = ctk.CTkLabel(frame, text="", text_color="red", font=("Arial", 12))
    aviso.pack(pady=(8, 0))

    def fazer_login():
        u = campo_usuario.get().strip()
        s = campo_senha.get()
        if not u or not s:
            mensagem(aviso, "Preencha todos os campos.", "orange")
            return
        if verificar_login(u, s):
            global usuario_logado
            usuario_logado = u
            tela_app()
        else:
            mensagem(aviso, "Usuário ou senha incorretos.", "red")

    ctk.CTkButton(frame, text="Entrar", height=40, command=fazer_login).pack(
        padx=20, pady=(12, 8), fill="x")

    ctk.CTkButton(frame, text="Criar conta", height=36, fg_color="transparent",
                  border_width=1, command=tela_cadastro).pack(padx=20, pady=(0, 20), fill="x")

# ══════════════════════════════════════════
#  TELA: CADASTRO
# ══════════════════════════════════════════

def tela_cadastro():
    limpar_janela()

    ctk.CTkLabel(app, text="Criar conta", font=("Arial", 28, "bold")).pack(pady=(50, 4))
    ctk.CTkLabel(app, text="Preencha os dados abaixo", font=("Arial", 13),
                 text_color="gray").pack(pady=(0, 30))

    frame = ctk.CTkFrame(app, corner_radius=16)
    frame.pack(padx=40, fill="x")

    ctk.CTkLabel(frame, text="Usuário", anchor="w").pack(padx=20, pady=(20, 2), fill="x")
    campo_usuario = ctk.CTkEntry(frame, placeholder_text="Escolha um usuário", height=38)
    campo_usuario.pack(padx=20, fill="x")

    ctk.CTkLabel(frame, text="Senha", anchor="w").pack(padx=20, pady=(12, 2), fill="x")
    campo_senha = ctk.CTkEntry(frame, placeholder_text="Escolha uma senha", show="*", height=38)
    campo_senha.pack(padx=20, fill="x")

    ctk.CTkLabel(frame, text="Confirmar senha", anchor="w").pack(padx=20, pady=(12, 2), fill="x")
    campo_confirmar = ctk.CTkEntry(frame, placeholder_text="Repita a senha", show="*", height=38)
    campo_confirmar.pack(padx=20, fill="x")

    aviso = ctk.CTkLabel(frame, text="", font=("Arial", 12))
    aviso.pack(pady=(8, 0))

    def fazer_cadastro():
        u = campo_usuario.get().strip()
        s = campo_senha.get()
        c = campo_confirmar.get()
        if not u or not s:
            mensagem(aviso, "Preencha todos os campos.", "orange")
            return
        if s != c:
            mensagem(aviso, "As senhas não coincidem.", "red")
            return
        if len(s) < 4:
            mensagem(aviso, "Senha deve ter ao menos 4 caracteres.", "orange")
            return
        if cadastrar_usuario(u, s):
            mensagem(aviso, "Conta criada! Faça login.", "green")
            app.after(1200, tela_login)
        else:
            mensagem(aviso, "Esse usuário já existe.", "red")

    ctk.CTkButton(frame, text="Cadastrar", height=40, command=fazer_cadastro).pack(
        padx=20, pady=(12, 8), fill="x")
    ctk.CTkButton(frame, text="← Voltar ao login", height=36, fg_color="transparent",
                  border_width=1, command=tela_login).pack(padx=20, pady=(0, 20), fill="x")

# ══════════════════════════════════════════
#  TELA: APP PRINCIPAL
# ══════════════════════════════════════════

def tela_app():
    limpar_janela()

    # cabeçalho
    topo = ctk.CTkFrame(app, corner_radius=0, height=60)
    topo.pack(fill="x")
    ctk.CTkLabel(topo, text=f"Olá, {usuario_logado} 👋",
                 font=("Arial", 16, "bold")).pack(side="left", padx=20, pady=15)
    ctk.CTkButton(topo, text="Sair", width=70, height=30,
                  fg_color="transparent", border_width=1,
                  command=tela_login).pack(side="right", padx=20, pady=15)

    # registrar peso
    frame_reg = ctk.CTkFrame(app, corner_radius=16)
    frame_reg.pack(padx=20, pady=20, fill="x")

    ctk.CTkLabel(frame_reg, text="Registrar peso", font=("Arial", 16, "bold"),
                 anchor="w").pack(padx=20, pady=(16, 4), fill="x")

    linha = ctk.CTkFrame(frame_reg, fg_color="transparent")
    linha.pack(padx=20, pady=(0, 8), fill="x")

    campo_peso = ctk.CTkEntry(linha, placeholder_text="Ex: 72.5", height=40, width=180)
    campo_peso.pack(side="left")

    ctk.CTkLabel(linha, text="kg", font=("Arial", 14)).pack(side="left", padx=8)

    aviso_peso = ctk.CTkLabel(frame_reg, text="", font=("Arial", 12))
    aviso_peso.pack()

    def registrar():
        txt = campo_peso.get().replace(",", ".").strip()
        try:
            peso = float(txt)
            if peso <= 0 or peso > 500:
                raise ValueError
        except ValueError:
            mensagem(aviso_peso, "Insira um peso válido (ex: 72.5).", "orange")
            return
        salvar_peso(usuario_logado, peso)
        campo_peso.delete(0, "end")
        mensagem(aviso_peso, f"✓ {peso} kg salvo hoje!", "green")
        atualizar_historico()

    ctk.CTkButton(linha, text="Salvar", height=40, width=100, command=registrar).pack(
        side="left", padx=(8, 0))

    ctk.CTkButton(frame_reg, text="", width=0, height=0).pack()  # espaçador

    # histórico
    frame_hist = ctk.CTkFrame(app, corner_radius=16)
    frame_hist.pack(padx=20, pady=(0, 20), fill="both", expand=True)

    ctk.CTkLabel(frame_hist, text="Histórico recente", font=("Arial", 16, "bold"),
                 anchor="w").pack(padx=20, pady=(16, 8), fill="x")

    lista_frame = ctk.CTkScrollableFrame(frame_hist, corner_radius=8)
    lista_frame.pack(padx=12, pady=(0, 12), fill="both", expand=True)

    def atualizar_historico():
        for w in lista_frame.winfo_children():
            w.destroy()
        rows = buscar_historico(usuario_logado)
        if not rows:
            ctk.CTkLabel(lista_frame, text="Nenhum registro ainda.",
                         text_color="gray").pack(pady=20)
            return
        for peso, data in rows:
            linha_h = ctk.CTkFrame(lista_frame, corner_radius=8, height=40)
            linha_h.pack(fill="x", pady=3)
            ctk.CTkLabel(linha_h, text=f"⚖  {peso} kg",
                         font=("Arial", 14, "bold")).pack(side="left", padx=16)
            ctk.CTkLabel(linha_h, text=data,
                         text_color="gray").pack(side="right", padx=16)

    atualizar_historico()
    # ══════════════════════════════════════════
#  INICIAR
# ══════════════════════════════════════════
 
iniciar_banco()
tela_login()
app.mainloop()
 

