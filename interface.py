import tkinter as tk
from tkinter import messagebox
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from memoria import criar_memoria, calcular_imc, atualizar_atributos
from batalha import calcular_recursos, calcular_combate, resolver_ataque, aplicar_dano
import habilidades as hab
import personagem_linhagem as pl
import linhagem as lin_mod

COR_FUNDO      = "#1a1a2e"
COR_PAINEL     = "#16213e"
COR_BORDA      = "#0f3460"
COR_DESTAQUE   = "#e94560"
COR_TEXTO      = "#eaeaea"
COR_TEXTO_DIM  = "#8888aa"
COR_PV         = "#e05252"
COR_PS         = "#52a8e0"
COR_PE         = "#9b52e0"
COR_BOTAO      = "#0f3460"
COR_ENTRADA    = "#0d1b2a"
COR_LOG_FUNDO  = "#0d1b2a"
COR_SLOT_VAZIO = "#0a1525"
COR_SLOT_CHEIO = "#1a3a5e"
COR_VERDE      = "#52e08a"

FONTE_TITULO  = ("Courier New", 15, "bold")
FONTE_LABEL   = ("Courier New", 10)
FONTE_LABEL_B = ("Courier New", 10, "bold")
FONTE_PEQUENA = ("Courier New", 9)
FONTE_LOG     = ("Courier New", 9)
FONTE_SLOT    = ("Courier New", 8)

NUM_SLOTS = 12

def botao(pai, texto, comando, largura=18, cor=None):
    bg = cor or COR_BOTAO
    b = tk.Button(pai, text=texto, command=comando,
        bg=bg, fg=COR_TEXTO, relief="flat",
        font=FONTE_LABEL_B, width=largura, cursor="hand2",
        activebackground=COR_DESTAQUE, activeforeground=COR_TEXTO,
        bd=0, padx=8, pady=6)
    b.bind("<Enter>", lambda e: b.config(bg=COR_DESTAQUE))
    b.bind("<Leave>", lambda e: b.config(bg=bg))
    return b

def campo(pai, largura=20):
    return tk.Entry(pai, bg=COR_ENTRADA, fg=COR_TEXTO,
        insertbackground=COR_TEXTO, relief="flat",
        font=FONTE_LABEL, width=largura,
        highlightthickness=1, highlightcolor=COR_BORDA,
        highlightbackground=COR_BORDA)

def label(pai, texto, fonte=None, cor=None, ancora="w", fundo=None):
    return tk.Label(pai, text=texto,
        bg=fundo or COR_PAINEL, fg=cor or COR_TEXTO,
        font=fonte or FONTE_LABEL, anchor=ancora)

def separador(pai, fundo=None):
    tk.Frame(pai, bg=fundo or COR_BORDA, height=1).pack(fill="x", pady=6)

def dropdown(pai, var, opcoes, largura=20):
    if not opcoes:
        opcoes = ["—"]
    m = tk.OptionMenu(pai, var, *opcoes)
    m.config(bg=COR_ENTRADA, fg=COR_TEXTO,
        activebackground=COR_BORDA, activeforeground=COR_TEXTO,
        relief="flat", font=FONTE_PEQUENA,
        highlightthickness=1, highlightbackground=COR_BORDA,
        width=largura)
    m["menu"].config(bg=COR_ENTRADA, fg=COR_TEXTO, font=FONTE_PEQUENA)
    return m

def scrollframe(pai):
    container = tk.Frame(pai, bg=COR_PAINEL)
    canvas = tk.Canvas(container, bg=COR_PAINEL, highlightthickness=0)
    sb = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
    fi = tk.Frame(canvas, bg=COR_PAINEL)
    fi.bind("<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=fi, anchor="nw")
    canvas.configure(yscrollcommand=sb.set)
    canvas.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")
    return container, fi


# ============================================================
class BarraRecurso(tk.Frame):
    def __init__(self, pai, rotulo, cor, maximo):
        super().__init__(pai, bg=COR_PAINEL)
        self._maximo = int(maximo)
        self._atual  = int(maximo)
        self._cor    = cor
        tk.Label(self, text=rotulo, bg=COR_PAINEL, fg=cor,
            font=FONTE_LABEL_B, width=4, anchor="w").pack(side="left")
        self._canvas = tk.Canvas(self, width=130, height=14,
            bg=COR_ENTRADA, highlightthickness=0)
        self._canvas.pack(side="left", padx=(4, 6))
        self._lbl = tk.Label(self,
            text=f"{self._maximo}/{self._maximo}",
            bg=COR_PAINEL, fg=COR_TEXTO, font=FONTE_PEQUENA,
            width=11, anchor="w")
        self._lbl.pack(side="left")
        self._desenhar()

    def _desenhar(self):
        self._canvas.delete("all")
        if self._maximo > 0:
            w = int(130 * self._atual / self._maximo)
            if w > 0:
                self._canvas.create_rectangle(
                    0, 0, min(w, 130), 14, fill=self._cor, outline="")

    def atualizar(self, novo):
        self._atual = max(0, int(novo))
        self._lbl.config(text=f"{self._atual}/{self._maximo}")
        self._desenhar()


# ============================================================
class PainelPersonagem(tk.Frame):
    def __init__(self, pai, memoria, lado):
        super().__init__(pai, bg=COR_PAINEL, bd=0)
        self.memoria = memoria
        r = memoria["recursos"]
        self._pv_max = int(r["pv_max"])
        self._ps_max = int(r["ps_max"])
        self._pe_max = int(r["pe_max"])
        self._construir(lado)

    def _construir(self, lado):
        m = self.memoria
        # Nome e IMC sempre âncora "w" (esquerda dentro do painel)
        tk.Label(self, text=m["nome"].upper(),
            bg=COR_PAINEL, fg=COR_DESTAQUE,
            font=FONTE_TITULO).pack(anchor="w", pady=(0, 2))
        tk.Label(self, text=f"IMC: {round(m['imc'], 2)}",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(anchor="w")
        separador(self)

        self.barra_pv = BarraRecurso(self, "PV", COR_PV, self._pv_max)
        self.barra_ps = BarraRecurso(self, "PS", COR_PS, self._ps_max)
        self.barra_pe = BarraRecurso(self, "PE", COR_PE, self._pe_max)
        for b in (self.barra_pv, self.barra_ps, self.barra_pe):
            b.pack(anchor="w", pady=2)

        separador(self)
        # Label de seção: lado direito mostra à direita, esquerdo à esquerda
        ancora_sec = "e" if lado == "dir" else "w"
        tk.Label(self, text="ATRIBUTOS",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(anchor=ancora_sec)
        for nome, at in m["atributos"].items():
            l = tk.Frame(self, bg=COR_PAINEL)
            l.pack(fill="x", pady=1)
            tk.Label(l, text=f"{nome}:", bg=COR_PAINEL,
                fg=COR_TEXTO_DIM, font=FONTE_PEQUENA,
                width=14, anchor="w").pack(side="left")
            tk.Label(l, text=str(at["valor"]),
                bg=COR_PAINEL, fg=COR_TEXTO,
                font=FONTE_LABEL_B).pack(side="left")

        separador(self)
        tk.Label(self, text="COMBATE",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(anchor=ancora_sec)
        c = m["combate"]
        for nome, val in [
            ("Atq. Físico",   c["ataque_fisico"]),
            ("Atq. Espirit.", c["ataque_espiritual"]),
            ("Defesa",        c["defesa"]),
            ("Resistência",   c["resistencia"]),
        ]:
            l = tk.Frame(self, bg=COR_PAINEL)
            l.pack(fill="x", pady=1)
            tk.Label(l, text=f"{nome}:", bg=COR_PAINEL,
                fg=COR_TEXTO_DIM, font=FONTE_PEQUENA,
                width=14, anchor="w").pack(side="left")
            tk.Label(l, text=str(val),
                bg=COR_PAINEL, fg=COR_TEXTO,
                font=FONTE_LABEL_B).pack(side="left")

    def atualizar_recursos(self):
        r = self.memoria["recursos"]
        self.barra_pv.atualizar(r["pv"])
        self.barra_ps.atualizar(r["ps"])
        self.barra_pe.atualizar(r["pe"])


# ============================================================
class TelaCriacao(tk.Frame):
    def __init__(self, master, ao_confirmar,
                 titulo="CRIAÇÃO DE PERSONAGEM",
                 subtitulo="Preencha os dados do seu personagem"):
        super().__init__(master, bg=COR_PAINEL)
        self.ao_confirmar = ao_confirmar
        self._titulo    = titulo
        self._subtitulo = subtitulo
        self._construir()

    def _construir(self):
        tk.Label(self, text=f"REVO  ·  {self._titulo}",
            bg=COR_PAINEL, fg=COR_DESTAQUE,
            font=FONTE_TITULO).pack(pady=(24, 4))
        tk.Label(self, text=self._subtitulo,
            bg=COR_PAINEL, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(pady=(0, 16))
        separador(self)

        form = tk.Frame(self, bg=COR_PAINEL)
        form.pack(padx=40)
        self.entradas = {}
        for rotulo, chave, tipo in [
            ("Nome", "nome", str),
            ("Peso (kg)", "peso", float),
            ("Altura (m)", "altura", float),
        ]:
            linha = tk.Frame(form, bg=COR_PAINEL)
            linha.pack(fill="x", pady=5)
            label(linha, f"{rotulo}:").pack(side="left", padx=(0, 10))
            e = campo(linha, largura=22)
            e.pack(side="right")
            self.entradas[chave] = (e, tipo)

        separador(self)
        tk.Label(self, text="QUESTIONÁRIO DE CARISMA",
            bg=COR_PAINEL, fg=COR_DESTAQUE,
            font=FONTE_LABEL_B).pack(pady=(8, 4))
        tk.Label(self, text="Responda de 1 a 5 cada pergunta",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(pady=(0, 10))

        perguntas = [
            "Confiança em situações sociais",
            "Capacidade de persuadir os outros",
            "Quão carismático você se considera",
            "Conforto ao liderar um grupo",
            "Frequência com que lê emoções alheias",
        ]
        self.carisma_vars = []
        cq = tk.Frame(self, bg=COR_PAINEL)
        cq.pack(padx=40)
        for i, pergunta in enumerate(perguntas):
            linha = tk.Frame(cq, bg=COR_PAINEL)
            linha.pack(fill="x", pady=3)
            label(linha, f"{i+1}. {pergunta}:",
                fonte=FONTE_PEQUENA).pack(side="left")
            var = tk.IntVar(value=3)
            self.carisma_vars.append(var)
            tk.Scale(linha, from_=1, to=5, orient="horizontal",
                variable=var, bg=COR_PAINEL, fg=COR_TEXTO,
                troughcolor=COR_BORDA, activebackground=COR_DESTAQUE,
                highlightthickness=0, length=120, font=FONTE_PEQUENA,
                bd=0, sliderlength=16).pack(side="right")

        separador(self)
        botao(self, "CONFIRMAR", self._confirmar,
            largura=22).pack(pady=16)

    def _confirmar(self):
        dados = {}
        for chave, (entrada, tipo) in self.entradas.items():
            v = entrada.get().strip()
            if not v:
                messagebox.showwarning("Campo vazio", f"Preencha: {chave}")
                return
            try:
                dados[chave] = tipo(v)
            except ValueError:
                messagebox.showerror("Inválido", f"Valor inválido: {chave}")
                return
        if dados["peso"] <= 0 or dados["altura"] <= 0:
            messagebox.showerror("Erro", "Peso e altura > 0.")
            return
        carisma_total = sum(v.get() for v in self.carisma_vars)
        self.ao_confirmar(dados, carisma_total)


# ============================================================
class TelaMenu(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=COR_FUNDO)
        self._construir()

    def _construir(self):
        tk.Frame(self, bg=COR_FUNDO, height=60).pack()
        tk.Label(self, text="⚔  REVO  ⚔",
            bg=COR_FUNDO, fg=COR_DESTAQUE,
            font=("Courier New", 32, "bold")).pack()
        tk.Label(self, text="PROJETO REVO RPG",
            bg=COR_FUNDO, fg=COR_TEXTO_DIM,
            font=("Courier New", 11)).pack(pady=(4, 2))
        tk.Label(self, text="AR Softworks™  ·  v0.1.0-alpha",
            bg=COR_FUNDO, fg="#444466",
            font=("Courier New", 9)).pack()
        tk.Frame(self, bg=COR_BORDA, height=1).pack(
            fill="x", padx=80, pady=40)
        f = tk.Frame(self, bg=COR_FUNDO)
        f.pack()
        botao(f, "▶  NEW GAME",
            self.master.iniciar_jogo, largura=22).pack(pady=10)
        botao(f, "✦  CONSTRUTOR DE HABILIDADES",
            self.master.mostrar_construtor, largura=30).pack(pady=6)
        botao(f, "📋  INVENTÁRIO DE HABILIDADES",
            lambda: self.master.mostrar_inventario(), largura=30).pack(pady=6)
        tk.Frame(f, bg=COR_BORDA, height=1).pack(fill="x", pady=8)
        botao(f, "👤  CONSTRUTOR DE PERSONAGEM",
            self.master.mostrar_construtor_linhagem, largura=30).pack(pady=6)
        botao(f, "📄  INVENTÁRIO DE PERSONAGENS",
            self.master.mostrar_inventario_linhagem, largura=30).pack(pady=6)
        tk.Frame(f, bg=COR_BORDA, height=1).pack(fill="x", pady=8)
        botao(f, "🌿  CONSTRUTOR DE LINHAGEM",
            self.master.mostrar_construtor_lin, largura=30).pack(pady=6)
        botao(f, "📜  INVENTÁRIO DE LINHAGENS",
            self.master.mostrar_inventario_lin, largura=30).pack(pady=6)



# ============================================================
class TelaConstrutor(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=COR_FUNDO)
        self._hab    = hab.habilidade_vazia()
        self._rolou  = False
        self._vars   = {}
        self._construir()

    def _construir(self):
        cab = tk.Frame(self, bg=COR_FUNDO)
        cab.pack(fill="x", padx=20, pady=(16, 4))
        tk.Label(cab, text="✦  CONSTRUTOR DE HABILIDADES",
            bg=COR_FUNDO, fg=COR_DESTAQUE,
            font=FONTE_TITULO).pack(side="left")
        botao(cab, "← Menu", self.master.mostrar_menu,
            largura=10).pack(side="right")
        tk.Frame(self, bg=COR_BORDA, height=1).pack(
            fill="x", padx=20, pady=4)

        corpo = tk.Frame(self, bg=COR_FUNDO)
        corpo.pack(fill="both", expand=True, padx=20, pady=8)

        col_esq = tk.Frame(corpo, bg=COR_PAINEL, padx=12, pady=8)
        col_esq.pack(side="left", fill="both", expand=True)
        cont, self._form = scrollframe(col_esq)
        cont.pack(fill="both", expand=True)
        self._construir_formulario()

        col_dir = tk.Frame(corpo, bg=COR_PAINEL,
            padx=12, pady=8, width=230)
        col_dir.pack(side="right", fill="y", padx=(12, 0))
        col_dir.pack_propagate(False)
        self._construir_ficha_viva(col_dir)

        # Só chama após formulário E ficha estarem completamente construídos
        self._atualizar_tipo_efeito()

        rod = tk.Frame(self, bg=COR_FUNDO)
        rod.pack(fill="x", padx=20, pady=8)
        botao(rod, "💾  Salvar Habilidade",
            self._salvar, largura=22).pack(side="left", padx=(0, 12))
        botao(rod, "📋  Ver Habilidades Salvas",
            lambda: self.master.mostrar_inventario(),
            largura=24).pack(side="left")

    def _construir_formulario(self):
        f = self._form

        self._secao(f, "NÍVEL DO PERSONAGEM")

        # Tabela de referência
        ref = tk.Frame(f, bg=COR_PAINEL)
        ref.pack(fill="x", pady=(0, 6))
        headers = ["Tier", "Nível", "Dados"]
        for i, h_txt in enumerate(headers):
            tk.Label(ref, text=h_txt, bg=COR_PAINEL,
                fg=COR_TEXTO_DIM, font=FONTE_PEQUENA,
                width=8, anchor="w").grid(row=0, column=i, padx=4)
        for t, info in hab.TIERS.items():
            tk.Label(ref, text=f"Tier {t}", bg=COR_PAINEL,
                fg=COR_TEXTO, font=FONTE_PEQUENA,
                width=8, anchor="w").grid(row=t, column=0, padx=4)
            tk.Label(ref,
                text=f"Lv {info['nivel_min']}–{info['nivel_max']}",
                bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA,
                width=8, anchor="w").grid(row=t, column=1, padx=4)
            tk.Label(ref, text=f"{info['dados']}d6", bg=COR_PAINEL,
                fg=COR_DESTAQUE, font=FONTE_PEQUENA,
                width=8, anchor="w").grid(row=t, column=2, padx=4)

        # Campo de nível + botão de rolar
        nivel_frame = tk.Frame(f, bg=COR_PAINEL)
        nivel_frame.pack(fill="x", pady=4)
        tk.Label(nivel_frame, text="Nível do personagem:",
            bg=COR_PAINEL, fg=COR_TEXTO,
            font=FONTE_LABEL).pack(side="left")
        self._entry_nivel = campo(nivel_frame, largura=5)
        self._entry_nivel.insert(0, "1")
        self._entry_nivel.pack(side="left", padx=8)

        self._lbl_tier_calc = tk.Label(nivel_frame, text="→  Tier 1",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_LABEL_B)
        self._lbl_tier_calc.pack(side="left")

        # Atualiza label de tier ao digitar
        self._entry_nivel.bind("<KeyRelease>", self._ao_digitar_nivel)

        pf = tk.Frame(f, bg=COR_PAINEL)
        pf.pack(fill="x", pady=6)
        botao(pf, "🎲 Rolar Pontos",
            self._rolar_pontos, largura=16).pack(side="left")
        self._lbl_pontos = tk.Label(pf, text="Pontos: —",
            bg=COR_PAINEL, fg=COR_DESTAQUE, font=FONTE_LABEL_B)
        self._lbl_pontos.pack(side="left", padx=12)
        separador(f)

        self._secao(f, "IDENTIFICAÇÃO")
        self._campo_texto(f, "Nome da Habilidade:", "nome")
        self._campo_texto(f, "Descrição:", "descricao")

        # Vínculo com personagem de linhagem
        tk.Label(f, text="Pertence ao personagem:",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(anchor="w", pady=(6, 0))
        self._vars["personagem_id"] = tk.StringVar(value="")
        self._vars["personagem_nome"] = tk.StringVar(value="Nenhum")
        frm_pers = tk.Frame(f, bg=COR_PAINEL)
        frm_pers.pack(fill="x", pady=2)
        self._lbl_pers = tk.Label(frm_pers,
            textvariable=self._vars["personagem_nome"],
            bg=COR_ENTRADA, fg=COR_VERDE,
            font=FONTE_PEQUENA, anchor="w", width=22)
        self._lbl_pers.pack(side="left", fill="x", expand=True)
        botao(frm_pers, "↺", self._escolher_personagem, largura=3).pack(side="left", padx=(4, 0))
        separador(f)

        self._secao(f, "CATEGORIA")
        self._radio_grupo(f, "categoria", [
            ("Física  — 3 pts", "Física"),
            ("Espiritual  — 5 pts", "Espiritual"),
        ], self._ao_mudar_categoria)

        self._lbl_orig_titulo = tk.Label(f, text="Origem:",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA)
        self._vars["origem"] = tk.StringVar(value="")
        self._om_origem = dropdown(f, self._vars["origem"],
            hab.ORIGENS_FISICAS, largura=24)
        self._vars["origem"].trace_add("write",
            lambda *a: self._ao_mudar_origem())

        self._lbl_escola = tk.Label(f, text="Escola de Magia:",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA)
        self._vars["escola"] = tk.StringVar(value="Alteração")
        self._om_escola = dropdown(f, self._vars["escola"],
            hab.ESCOLAS_MAGIA, largura=18)
        self._vars["escola"].trace_add("write",
            lambda *a: self._atualizar_ficha())
        separador(f)

        self._secao(f, "TIPO")
        self._radio_grupo(f, "tipo", [
            ("Ativa  — 2 pts", "Ativa"),
            ("Reação  — 3 pts", "Reação"),
            ("Passiva  — 5 pts", "Passiva"),
        ])
        separador(f)

        self._secao(f, "RECURSO CONSUMIDO")
        self._radio_grupo(f, "recurso", [
            ("PV — 1 pt", "PV"), ("PS — 2 pts", "PS"),
            ("PE — 3 pts", "PE"), ("PC — 3 pts", "PC"),
        ])
        lq = tk.Frame(f, bg=COR_PAINEL)
        lq.pack(fill="x", pady=2)
        tk.Label(lq, text="Quantidade consumida:",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(side="left")
        self._entry_custo = campo(lq, largura=6)
        self._entry_custo.insert(0, "10")
        self._entry_custo.pack(side="left", padx=8)
        separador(f)

        self._secao(f, "ALCANCE")

        # Tipo de unidade de distância
        unid_frame = tk.Frame(f, bg=COR_PAINEL)
        unid_frame.pack(fill="x", pady=(0, 4))
        tk.Label(unid_frame, text="Unidade de distância:",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(side="left")
        self._vars["unidade_distancia"] = tk.StringVar(value="Tiles")
        for unid in hab.UNIDADES_DISTANCIA:
            tk.Radiobutton(unid_frame, text=unid,
                variable=self._vars["unidade_distancia"], value=unid,
                bg=COR_PAINEL, fg=COR_TEXTO, selectcolor=COR_BORDA,
                activebackground=COR_PAINEL, font=FONTE_PEQUENA,
                command=self._atualizar_ficha).pack(side="left", padx=6)

        self._radio_grupo(f, "alcance", [
            (f"{k}  — {v} pt{'s' if v!=1 else ''}", k)
            for k, v in hab.CUSTOS["alcance"].items()])
        separador(f)

        self._secao(f, "ÁREA DE EFEITO")
        self._radio_grupo(f, "area", [
            (f"{k}  — {v} pt{'s' if v!=1 else ''}", k)
            for k, v in hab.CUSTOS["area"].items()])
        separador(f)

        self._secao(f, "IMAGEM DA HABILIDADE  (PNG ou JPEG → salvo em WebP)")
        img_frame = tk.Frame(f, bg=COR_PAINEL)
        img_frame.pack(fill="x", pady=4)
        self._lbl_img = tk.Label(img_frame, text="Nenhuma imagem selecionada",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA)
        self._lbl_img.pack(side="left", expand=True, anchor="w")
        botao(img_frame, "📁 Selecionar", self._selecionar_imagem,
            largura=14).pack(side="right")
        self._imagem_origem = None   # path original antes de converter
        separador(f)

        self._secao(f, "PODER")
        self._radio_grupo(f, "poder", [
            (f"{k}  — {v} pt{'s' if v!=1 else ''}", k)
            for k, v in hab.CUSTOS["poder"].items()])
        separador(f)

        self._secao(f, "EFEITO PRIMÁRIO")
        self._vars["familia"] = tk.StringVar(value="Ataque")
        self._vars["efeito_primario"] = tk.StringVar(value="")
        fam_f = tk.Frame(f, bg=COR_PAINEL)
        fam_f.pack(fill="x", pady=2)
        for fam in hab.EFEITOS_PRIMARIOS:
            tk.Radiobutton(fam_f, text=fam,
                variable=self._vars["familia"], value=fam,
                bg=COR_PAINEL, fg=COR_TEXTO, selectcolor=COR_BORDA,
                activebackground=COR_PAINEL, font=FONTE_PEQUENA,
                command=self._ao_mudar_familia).pack(side="left", padx=2)
        self._om_ef_prim = dropdown(f, self._vars["efeito_primario"],
            hab.EFEITOS_PRIMARIOS["Ataque"], largura=22)
        self._om_ef_prim.pack(fill="x", pady=4)
        self._vars["efeito_primario"].trace_add("write",
            lambda *a: (self._atualizar_status_disponiveis(), self._atualizar_ficha()))
        self._construir_bloco_tipo(f, "prim")
        separador(f)

        self._secao(f, "EFEITO SECUNDÁRIO")
        self._vars["efeito_secundario"] = tk.StringVar(value="Nenhum")
        dropdown(f, self._vars["efeito_secundario"],
            hab.EFEITOS_SECUNDARIOS, largura=22).pack(fill="x", pady=4)
        self._vars["efeito_secundario"].trace_add("write",
            lambda *a: self._atualizar_ficha())
        self._construir_bloco_tipo(f, "sec")
        separador(f)

        self._secao(f, "RARIDADE")
        self._vars["raridade"] = tk.StringVar(value="Comum")
        frm_rar = tk.Frame(f, bg=COR_PAINEL)
        frm_rar.pack(fill="x", pady=4)
        for r in hab.RARIDADES:
            custo = hab.CUSTO_PH_RARIDADE[r]
            tk.Radiobutton(frm_rar, text=f"{r} ({custo} PH)",
                variable=self._vars["raridade"], value=r,
                bg=COR_PAINEL, fg=COR_TEXTO, selectcolor=COR_BORDA,
                activebackground=COR_PAINEL, font=FONTE_PEQUENA,
                command=self._atualizar_ficha).pack(anchor="w")
        separador(f)

        self._secao(f, "LIMITAÇÕES (reduzem custo)")
        self._vars_lim = {}
        for lim, custo in hab.CUSTOS["limitacoes"].items():
            var = tk.BooleanVar(value=False)
            self._vars_lim[lim] = var
            tk.Checkbutton(f, text=f"{lim}  ({custo:+d} pt)",
                variable=var, command=self._atualizar_ficha,
                bg=COR_PAINEL, fg=COR_TEXTO, selectcolor=COR_BORDA,
                activebackground=COR_PAINEL,
                font=FONTE_PEQUENA).pack(anchor="w")

    def _construir_bloco_tipo(self, pai, prefixo):
        """Cria subseção de Tipo de Efeito + Duração + Condição + Status aninhado."""
        chave_tipo  = f"tipo_efeito_{prefixo}"
        chave_dur   = f"duracao_{prefixo}"
        chave_cond  = f"condicao_{prefixo}"
        chave_st    = f"status_{prefixo}"
        chave_st_te = f"tipo_efeito_status_{prefixo}"
        chave_st_dur= f"duracao_status_{prefixo}"

        frm = tk.Frame(pai, bg=COR_PAINEL,
            highlightthickness=1, highlightbackground=COR_BORDA)
        frm.pack(fill="x", pady=(2, 4), padx=4)

        tk.Label(frm, text="Tipo de efeito:",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(anchor="w", padx=6, pady=(4, 0))

        self._vars[chave_tipo] = tk.StringVar(value="Efeito Imediato")
        dropdown(frm, self._vars[chave_tipo],
            hab.TIPOS_EFEITO, largura=26).pack(fill="x", padx=6, pady=2)

        # Duração
        frm_dur = tk.Frame(frm, bg=COR_PAINEL)
        tk.Label(frm_dur, text="Duração (turnos):",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(anchor="w", padx=6)
        self._vars[chave_dur] = tk.StringVar(value="1")
        sp = tk.Spinbox(frm_dur, from_=1, to=20,
            textvariable=self._vars[chave_dur],
            width=6, bg=COR_ENTRADA, fg=COR_TEXTO,
            buttonbackground=COR_BORDA, relief="flat",
            font=FONTE_PEQUENA, command=self._atualizar_ficha)
        sp.pack(anchor="w", padx=6, pady=(0, 4))
        sp.bind("<KeyRelease>", lambda *a: self._atualizar_ficha())

        # Condição
        frm_cond = tk.Frame(frm, bg=COR_PAINEL)
        tk.Label(frm_cond, text="Condição:",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(anchor="w", padx=6)
        self._vars[chave_cond] = tk.StringVar()
        e = campo(frm_cond, largura=26)
        e.config(textvariable=self._vars[chave_cond])
        e.pack(fill="x", padx=6, pady=(0, 4))
        self._vars[chave_cond].trace_add("write", lambda *a: self._atualizar_ficha())

        # Status aninhado (aparece só se tipo for compatível)
        frm_st = tk.Frame(frm, bg=COR_ENTRADA,
            highlightthickness=1, highlightbackground=COR_PE)
        tk.Label(frm_st, text="  └ Status Aplicado:",
            bg=COR_ENTRADA, fg=COR_PE,
            font=FONTE_PEQUENA).pack(anchor="w", padx=8, pady=(4, 0))
        self._vars[chave_st] = tk.StringVar(value="Nenhum")
        om_st = dropdown(frm_st, self._vars[chave_st],
            hab.STATUS_POSSIVEIS, largura=24)
        om_st.pack(fill="x", padx=8, pady=2)
        self._vars[chave_st].trace_add("write", lambda *a: self._atualizar_ficha())

        # Guarda referência para atualizar opções depois
        if not hasattr(self, "_om_status"):
            self._om_status = {}
        self._om_status[prefixo] = (om_st, chave_st)

        # Tipo de efeito do status
        tk.Label(frm_st, text="  └ Tipo do status:",
            bg=COR_ENTRADA, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(anchor="w", padx=8)
        self._vars[chave_st_te] = tk.StringVar(value="Efeito Imediato")
        dropdown(frm_st, self._vars[chave_st_te],
            hab.TIPOS_EFEITO, largura=24).pack(fill="x", padx=8, pady=2)

        # Duração do status
        frm_st_dur = tk.Frame(frm_st, bg=COR_ENTRADA)
        tk.Label(frm_st_dur, text="  └ Duração (turnos):",
            bg=COR_ENTRADA, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(anchor="w", padx=8)
        self._vars[chave_st_dur] = tk.StringVar(value="1")
        sp2 = tk.Spinbox(frm_st_dur, from_=1, to=20,
            textvariable=self._vars[chave_st_dur],
            width=6, bg=COR_ENTRADA, fg=COR_TEXTO,
            buttonbackground=COR_BORDA, relief="flat",
            font=FONTE_PEQUENA, command=self._atualizar_ficha)
        sp2.pack(anchor="w", padx=8, pady=(0, 4))
        sp2.bind("<KeyRelease>", lambda *a: self._atualizar_ficha())

        self._vars[chave_st_te].trace_add("write",
            lambda *a, f=frm_st_dur, k=chave_st_te: (
                f.pack(fill="x") if self._vars[k].get() in hab.EFEITO_COM_DURACAO
                else f.pack_forget(),
                self._atualizar_ficha()
            ))

        def ao_mudar(*a):
            te = self._vars[chave_tipo].get()
            frm_dur.pack(fill="x") if te in hab.EFEITO_COM_DURACAO \
                else frm_dur.pack_forget()
            frm_cond.pack(fill="x") if te in hab.EFEITO_COM_CONDICAO \
                else frm_cond.pack_forget()
            frm_st.pack(fill="x", padx=4, pady=(0,4)) \
                if te in hab.EFEITO_COM_STATUS else frm_st.pack_forget()
            self._atualizar_ficha()

        self._vars[chave_tipo].trace_add("write", ao_mudar)

    def _atualizar_status_disponiveis(self):
        """Atualiza as opções de status aninhado conforme o efeito primário selecionado."""
        efeito = self._vars.get("efeito_primario", tk.StringVar()).get()
        opcoes = hab.STATUS_POR_EFEITO.get(efeito, hab.STATUS_POSSIVEIS)
        for prefixo, (om, chave_var) in getattr(self, "_om_status", {}).items():
            menu = om["menu"]
            menu.delete(0, "end")
            atual = self._vars[chave_var].get()
            if atual not in opcoes:
                self._vars[chave_var].set("Nenhum")
            for s in opcoes:
                menu.add_command(label=s,
                    command=lambda v=s, k=chave_var: self._vars[k].set(v))

    def _escolher_personagem(self):
        """Abre popup para selecionar o personagem de linhagem dono desta habilidade."""
        personagens = pl.listar_personagens()
        popup = tk.Toplevel(self)
        popup.title("Selecionar Personagem")
        popup.configure(bg=COR_FUNDO)
        popup.geometry("340x420")
        popup.grab_set()
        tk.Label(popup, text="Selecione o personagem:",
            bg=COR_FUNDO, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(anchor="w", padx=16, pady=(12, 4))

        # Opção "Nenhum"
        def _set(pid, pnome):
            self._vars["personagem_id"].set(pid)
            self._vars["personagem_nome"].set(pnome or "Nenhum")
            popup.destroy()

        botao(popup, "✕  Nenhum",
            lambda: _set("", "Nenhum"), largura=30).pack(
            fill="x", padx=16, pady=2)

        tk.Frame(popup, bg=COR_BORDA, height=1).pack(fill="x", padx=16, pady=6)

        frm_lista = tk.Frame(popup, bg=COR_FUNDO)
        frm_lista.pack(fill="both", expand=True, padx=16)

        if not personagens:
            tk.Label(frm_lista,
                text="Nenhum personagem criado ainda.\nCrie um no menu principal.",
                bg=COR_FUNDO, fg=COR_TEXTO_DIM,
                font=FONTE_PEQUENA).pack(pady=20)
        else:
            for p in personagens:
                rar = pl.RARIDADES.get(p["raridade"], {})
                txt = f"{p['nome']}  [{rar.get('label', p['raridade'])}]"
                botao(frm_lista, txt,
                    lambda pid=p["id"], pnome=p["nome"]: _set(pid, pnome),
                    largura=34).pack(fill="x", pady=2)

    def _atualizar_tipo_efeito(self):
        """Mantido para compatibilidade — lógica migrada para _construir_bloco_tipo."""
        self._atualizar_ficha()

    def _construir_ficha_viva(self, pai):
        tk.Label(pai, text="FICHA DA HABILIDADE",
            bg=COR_PAINEL, fg=COR_DESTAQUE,
            font=FONTE_LABEL_B).pack(pady=(8, 4))
        separador(pai)
        self._ficha_txt = tk.Text(pai, bg=COR_ENTRADA, fg=COR_TEXTO,
            font=FONTE_PEQUENA, relief="flat", state="disabled",
            wrap="word", width=26, height=28, highlightthickness=0)
        self._ficha_txt.pack(fill="both", expand=True)
        separador(pai)
        self._lbl_pts = tk.Label(pai, text="Pontos: —/—",
            bg=COR_PAINEL, fg=COR_VERDE, font=FONTE_LABEL_B)
        self._lbl_pts.pack()

    def _secao(self, pai, texto):
        tk.Label(pai, text=texto, bg=COR_PAINEL,
            fg=COR_DESTAQUE, font=FONTE_PEQUENA).pack(
            anchor="w", pady=(6, 2))

    def _campo_texto(self, pai, rotulo, chave):
        linha = tk.Frame(pai, bg=COR_PAINEL)
        linha.pack(fill="x", pady=3)
        tk.Label(linha, text=rotulo, bg=COR_PAINEL,
            fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(anchor="w")
        e = campo(linha, largura=30)
        e.pack(fill="x")
        self._vars[chave] = e

    def _radio_grupo(self, pai, chave, opcoes, comando=None):
        self._vars[chave] = tk.StringVar(value="")
        for texto, valor in opcoes:
            tk.Radiobutton(pai, text=texto,
                variable=self._vars[chave], value=valor,
                bg=COR_PAINEL, fg=COR_TEXTO, selectcolor=COR_BORDA,
                activebackground=COR_PAINEL, font=FONTE_PEQUENA,
                command=comando or self._atualizar_ficha).pack(anchor="w")

    def _ao_digitar_nivel(self, event=None):
        """Atualiza label do Tier ao vivo enquanto o jogador digita o nível."""
        try:
            nivel = int(self._entry_nivel.get())
            tier  = hab.tier_do_nivel(nivel)
            dados = hab.TIERS[tier]["dados"]
            self._lbl_tier_calc.config(
                text=f"→  Tier {tier}  ({dados}d6)",
                fg=COR_VERDE)
        except ValueError:
            self._lbl_tier_calc.config(text="→  nível inválido",
                fg=COR_DESTAQUE)
        # Se já tinha rolado, avisa que precisa rolar de novo
        if self._rolou:
            self._rolou = False
            self._lbl_pontos.config(
                text="Pontos: — (role novamente)")
        self._atualizar_ficha()

    def _rolar_pontos(self):
        try:
            nivel = int(self._entry_nivel.get())
            if nivel < 1:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Nível inválido",
                "Digite um nível válido (1–35) antes de rolar.")
            return
        tier  = hab.tier_do_nivel(nivel)
        pts   = hab.rolar_pontos(tier)
        dados = hab.TIERS[tier]["dados"]
        self._hab["tier"]       = tier
        self._hab["pontos_max"] = pts
        self._hab["nivel"]      = nivel
        self._rolou = True
        self._lbl_tier_calc.config(
            text=f"→  Tier {tier}  ({dados}d6)", fg=COR_VERDE)
        self._lbl_pontos.config(
            text=f"Nível {nivel}  |  Tier {tier}  |  {dados}d6 = {pts} pts")
        self._atualizar_ficha()

    def _ao_mudar_categoria(self):
        cat = self._vars["categoria"].get()
        origens = (hab.ORIGENS_FISICAS if cat == "Física"
                   else hab.ORIGENS_ESPIRITUAIS)
        self._om_origem["menu"].delete(0, "end")
        self._vars["origem"].set(origens[0])
        for o in origens:
            self._om_origem["menu"].add_command(
                label=o, command=lambda v=o: self._vars["origem"].set(v))
        self._lbl_orig_titulo.pack(anchor="w", pady=(4, 0))
        self._om_origem.pack(fill="x", pady=2)
        self._atualizar_ficha()

    def _ao_mudar_origem(self):
        if self._vars["origem"].get() == "Magia":
            self._lbl_escola.pack(anchor="w", pady=(4, 0))
            self._om_escola.pack(fill="x", pady=2)
        else:
            self._lbl_escola.pack_forget()
            self._om_escola.pack_forget()
        self._atualizar_ficha()

    def _ao_mudar_familia(self):
        fam    = self._vars["familia"].get()
        efeitos = hab.EFEITOS_PRIMARIOS[fam]
        self._om_ef_prim["menu"].delete(0, "end")
        self._vars["efeito_primario"].set(efeitos[0])
        for e in efeitos:
            self._om_ef_prim["menu"].add_command(
                label=e, command=lambda v=e: self._vars["efeito_primario"].set(v))
        self._atualizar_status_disponiveis()

    def _selecionar_imagem(self):
        from tkinter import filedialog
        path = filedialog.askopenfilename(
            title="Selecionar imagem da habilidade",
            filetypes=[
                ("Imagens", "*.png *.jpg *.jpeg *.PNG *.JPG *.JPEG"),
                ("PNG", "*.png"), ("JPEG", "*.jpg *.jpeg"),
            ]
        )
        if not path:
            return
        self._imagem_origem = path
        nome_curto = os.path.basename(path)
        if len(nome_curto) > 40:
            nome_curto = "…" + nome_curto[-37:]
        self._lbl_img.config(
            text=f"✓ {nome_curto}", fg=COR_VERDE)

    def _coletar(self):
        h = self._hab
        # tier já é gravado em _rolar_pontos, não lê de var separada
        for chave in ("nome", "descricao"):
            w = self._vars.get(chave)
            if w and hasattr(w, "get"):
                h[chave] = w.get().strip()
        for chave in ("categoria", "tipo", "recurso", "alcance", "area",
                      "poder", "efeito_primario", "efeito_secundario",
                      "unidade_distancia", "raridade", "personagem_id"):
            v = self._vars.get(chave)
            if isinstance(v, tk.StringVar):
                h[chave] = v.get()

        # Tipo de efeito, duração, condição e status aninhado por bloco
        for prefixo in ("prim", "sec"):
            chave_tipo   = f"tipo_efeito_{prefixo}"
            chave_dur    = f"duracao_{prefixo}"
            chave_cond   = f"condicao_{prefixo}"
            chave_st     = f"status_{prefixo}"
            chave_st_te  = f"tipo_efeito_status_{prefixo}"
            chave_st_dur = f"duracao_status_{prefixo}"
            te = self._vars.get(chave_tipo, tk.StringVar()).get()
            h[chave_tipo] = te
            try:
                h[chave_dur] = int(self._vars[chave_dur].get()) \
                    if te in hab.EFEITO_COM_DURACAO else 0
            except (ValueError, KeyError):
                h[chave_dur] = 0
            h[chave_cond] = self._vars.get(chave_cond, tk.StringVar()).get() \
                if te in hab.EFEITO_COM_CONDICAO else ""
            if te in hab.EFEITO_COM_STATUS:
                h[chave_st]    = self._vars.get(chave_st, tk.StringVar()).get()
                te_st = self._vars.get(chave_st_te, tk.StringVar()).get()
                h[chave_st_te] = te_st
                try:
                    h[chave_st_dur] = int(self._vars[chave_st_dur].get()) \
                        if te_st in hab.EFEITO_COM_DURACAO else 0
                except (ValueError, KeyError):
                    h[chave_st_dur] = 0
            else:
                h[chave_st]     = "Nenhum"
                h[chave_st_te]  = "Efeito Imediato"
                h[chave_st_dur] = 0
        h["origem"] = self._vars["origem"].get() \
            if "origem" in self._vars else None
        h["escola"] = (self._vars["escola"].get()
            if h.get("origem") == "Magia" else None)
        try:
            h["custo_recurso"] = int(self._entry_custo.get())
        except (ValueError, AttributeError):
            h["custo_recurso"] = 0
        h["limitacoes"] = [lim for lim, var in self._vars_lim.items()
                           if var.get()] if hasattr(self, "_vars_lim") else []
        return h

    def _atualizar_ficha(self):
        h = self._coletar()
        usados    = hab.calcular_pontos_usados(h)
        pts_max   = h["pontos_max"]
        restantes = pts_max - usados
        cor = COR_VERDE if restantes >= 0 else COR_DESTAQUE
        self._lbl_pts.config(
            text=f"Usados: {usados}/{pts_max}  (restam {max(0,restantes)})",
            fg=cor)
        rar = h.get("raridade", "Comum")
        ph  = hab.CUSTO_PH_RARIDADE.get(rar, 1)
        pid = h.get("personagem_id", "")
        pnome = pl.resolver_nome(pid, "Nenhum") if pid else "Nenhum"
        linhas = [
            f"Nome: {h.get('nome','—') or '—'}",
            f"Nível: {h.get('nivel','—')}  |  Tier: {h['tier']}",
            f"Pts: {usados}/{pts_max}  |  {rar} ({ph} PH)",
            f"Personagem: {pnome}",
            "",
            f"Categoria: {h.get('categoria','—') or '—'}",
            f"Tipo: {h.get('tipo','—') or '—'}",
            f"Origem: {h.get('origem','—') or '—'}",
        ]
        if h.get("escola"):
            linhas.append(f"Escola: {h['escola']}")
        linhas += [
            "",
            f"Recurso: {h.get('recurso','—') or '—'} ({h.get('custo_recurso',0)})",
            f"Alcance: {h.get('alcance','—')} [{h.get('unidade_distancia','Tiles')}]",
            f"Área: {h.get('area','—')}",
            f"Poder: {h.get('poder','—')}",
            "",
            f"Ef. Prim.: {h.get('efeito_primario','—') or '—'}",
        ]
        te_p = h.get("tipo_efeito_prim", "Efeito Imediato")
        linhas.append(f"  ↳ {te_p}")
        if te_p in hab.EFEITO_COM_DURACAO:
            linhas.append(f"  ↳ Duração: {h.get('duracao_prim',1)} turno(s)")
        if te_p in hab.EFEITO_COM_CONDICAO and h.get("condicao_prim"):
            linhas.append(f"  ↳ Condição: {h['condicao_prim']}")
        if te_p in hab.EFEITO_COM_STATUS and h.get("status_prim","Nenhum") != "Nenhum":
            linhas.append(f"  ↳ Status: {h['status_prim']}")
            te_sp = h.get("tipo_efeito_status_prim","Efeito Imediato")
            linhas.append(f"     ↳ {te_sp}")
            if te_sp in hab.EFEITO_COM_DURACAO:
                linhas.append(f"     ↳ Duração: {h.get('duracao_status_prim',1)} turno(s)")
        linhas += [
            "",
            f"Ef. Sec.: {h.get('efeito_secundario','Nenhum')}",
        ]
        te_s = h.get("tipo_efeito_sec", "Efeito Imediato")
        if h.get("efeito_secundario","Nenhum") != "Nenhum":
            linhas.append(f"  ↳ {te_s}")
            if te_s in hab.EFEITO_COM_DURACAO:
                linhas.append(f"  ↳ Duração: {h.get('duracao_sec',1)} turno(s)")
            if te_s in hab.EFEITO_COM_CONDICAO and h.get("condicao_sec"):
                linhas.append(f"  ↳ Condição: {h['condicao_sec']}")
            if te_s in hab.EFEITO_COM_STATUS and h.get("status_sec","Nenhum") != "Nenhum":
                linhas.append(f"  ↳ Status: {h['status_sec']}")
                te_ss = h.get("tipo_efeito_status_sec","Efeito Imediato")
                linhas.append(f"     ↳ {te_ss}")
                if te_ss in hab.EFEITO_COM_DURACAO:
                    linhas.append(f"     ↳ Duração: {h.get('duracao_status_sec',1)} turno(s)")
        if h.get("limitacoes"):
            linhas += ["", "Limitações:"]
            for lim in h["limitacoes"]:
                linhas.append(f"  · {lim}")
        self._ficha_txt.config(state="normal")
        self._ficha_txt.delete("1.0", "end")
        self._ficha_txt.insert("1.0", "\n".join(linhas))
        self._ficha_txt.config(state="disabled")

    def _salvar(self):
        if not self._rolou:
            messagebox.showwarning("Atenção", "Role os pontos antes de salvar.")
            return
        h = self._coletar()
        valido, msg = hab.habilidade_valida(h)
        if not valido:
            messagebox.showerror("Inválida", msg)
            return

        # Converte imagem para WebP se selecionada
        if self._imagem_origem:
            try:
                self._lbl_img.config(
                    text="⏳ Convertendo imagem...", fg=COR_TEXTO_DIM)
                self.update_idletasks()   # força atualização da UI
                webp_path = hab.converter_imagem_webp(
                    self._imagem_origem, h["nome"])
                h["imagem_path"] = webp_path
                kb = os.path.getsize(webp_path) // 1024 or "<1"
                self._lbl_img.config(
                    text=f"✓ WebP 128×128px — {kb}KB",
                    fg=COR_VERDE)
            except Exception as e:
                self._lbl_img.config(
                    text="✗ Falha na imagem", fg=COR_DESTAQUE)
                messagebox.showwarning("Imagem",
                    f"Não foi possível converter a imagem:\n{e}\n\n"
                    "A habilidade será salva sem imagem.")
                h["imagem_path"] = None

        hid = hab.salvar_habilidade(h)
        img_info = "\nImagem: 128×128px WebP" if h.get("imagem_path") else ""
        messagebox.showinfo("Salvo!",
            f"Habilidade '{h['nome']}' salva!\nID: {hid}{img_info}")


# ============================================================
class TelaInventario(tk.Frame):
    def __init__(self, master, ao_confirmar=None):
        super().__init__(master, bg=COR_FUNDO)
        self._ao_confirmar = ao_confirmar
        self._construir()

    def _construir(self):
        cab = tk.Frame(self, bg=COR_FUNDO)
        cab.pack(fill="x", padx=20, pady=(16, 4))
        tk.Label(cab, text="⚔  INVENTÁRIO DE HABILIDADES",
            bg=COR_FUNDO, fg=COR_DESTAQUE,
            font=FONTE_TITULO).pack(side="left")
        if self._ao_confirmar:
            botao(cab, "▶ Iniciar Batalha",
                self._ao_confirmar, largura=18,
                cor="#1a4a1a").pack(side="right")
        else:
            botao(cab, "← Menu",
                self.master.mostrar_menu, largura=10).pack(side="right")
        tk.Frame(self, bg=COR_BORDA, height=1).pack(
            fill="x", padx=20, pady=4)

        # Slots
        sf = tk.Frame(self, bg=COR_FUNDO)
        sf.pack(fill="x", padx=20, pady=8)
        tk.Label(sf, text="SLOTS EQUIPADOS  (ativa + passiva vinculada)",
            bg=COR_FUNDO, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(anchor="w")
        self._slot_frames  = []   # frames das ativas
        self._passiva_frames = []  # frames das passivas (um por slot)
        # 2 linhas de 6 slots
        for linha in range(2):
            row = tk.Frame(sf, bg=COR_FUNDO)
            row.pack(fill="x", pady=2)
            for col in range(6):
                i = linha * 6 + col
                # Container do par ativa+passiva
                par = tk.Frame(row, bg=COR_FUNDO)
                par.pack(side="left", padx=3)

                # Slot ATIVO (64×64)
                frm_at = tk.Frame(par, bg=COR_SLOT_VAZIO, width=64, height=64,
                    relief="flat", highlightthickness=1,
                    highlightbackground=COR_BORDA)
                frm_at.pack()
                frm_at.pack_propagate(False)
                tk.Label(frm_at, text=f"[{i+1}]", bg=COR_SLOT_VAZIO,
                    fg=COR_TEXTO_DIM, font=FONTE_SLOT).pack(expand=True)
                self._slot_frames.append(frm_at)

                # Sub-slot PASSIVA (64×20) abaixo do ativo
                frm_pas = tk.Frame(par, bg=COR_SLOT_VAZIO, width=64, height=20,
                    relief="flat", highlightthickness=1,
                    highlightbackground=COR_BORDA)
                frm_pas.pack(pady=(1, 0))
                frm_pas.pack_propagate(False)
                tk.Label(frm_pas, text="passiva", bg=COR_SLOT_VAZIO,
                    fg="#333355", font=("Courier New", 6)).pack(expand=True)
                self._passiva_frames.append(frm_pas)
        tk.Frame(self, bg=COR_BORDA, height=1).pack(
            fill="x", padx=20, pady=4)

        # Lista + detalhe
        corpo = tk.Frame(self, bg=COR_FUNDO)
        corpo.pack(fill="both", expand=True, padx=20)
        tk.Label(corpo, text="HABILIDADES CRIADAS",
            bg=COR_FUNDO, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(anchor="w", pady=(0, 4))

        lista_outer = tk.Frame(corpo, bg=COR_PAINEL)
        lista_outer.pack(side="left", fill="both", expand=True)
        cont, self._lista = scrollframe(lista_outer)
        cont.pack(fill="both", expand=True)

        self._painel_det = tk.Frame(corpo, bg=COR_PAINEL,
            padx=12, pady=8, width=300)
        self._painel_det.pack(side="right", fill="y", padx=(12, 0))
        self._painel_det.pack_propagate(False)
        tk.Label(self._painel_det, text="Selecione uma\nhabilidade",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(expand=True)

        rod = tk.Frame(self, bg=COR_FUNDO)
        rod.pack(fill="x", padx=20, pady=8)
        botao(rod, "✦ Nova Habilidade",
            self.master.mostrar_construtor, largura=20).pack(side="left")

        self._atualizar_lista()
        self._atualizar_slots()

    def _atualizar_lista(self):
        for w in self._lista.winfo_children():
            w.destroy()
        habs = hab.listar_habilidades()
        if not habs:
            tk.Label(self._lista,
                text="Nenhuma habilidade criada ainda.",
                bg=COR_PAINEL, fg=COR_TEXTO_DIM,
                font=FONTE_PEQUENA).pack(pady=20)
            return
        for h in habs:
            self._criar_item(h)

    def _criar_item(self, h):
        cf = COR_SLOT_CHEIO if h.get("equipada") else COR_PAINEL
        item = tk.Frame(self._lista, bg=cf,
            highlightthickness=1, highlightbackground=COR_BORDA,
            cursor="hand2")
        item.pack(fill="x", pady=2, padx=2)

        # Linha 1: nome + tier + ID + botão deletar
        l1 = tk.Frame(item, bg=cf)
        l1.pack(fill="x", padx=8, pady=(6, 1))

        tk.Label(l1, text=h["nome"], bg=cf,
            fg=COR_DESTAQUE, font=FONTE_LABEL_B).pack(side="left")
        tk.Label(l1, text=f"  Tier {h['tier']}  |  ID: {h['id']}",
            bg=cf, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(side="left")
        if h.get("equipada"):
            tk.Label(l1, text=f"  ✓ Slot {h['slot']+1}",
                bg=cf, fg=COR_VERDE,
                font=FONTE_PEQUENA).pack(side="left", padx=(4, 0))

        # Botão deletar — usa tk.Button com command, sem bind de clique
        tk.Button(l1, text="🗑",
            command=lambda hid=h["id"]: self._deletar(hid),
            bg="#3a0a0a", fg="#ff6666", relief="flat",
            font=FONTE_PEQUENA, cursor="hand2",
            activebackground=COR_DESTAQUE, activeforeground=COR_TEXTO,
            bd=0, padx=6, pady=2).pack(side="right")

        # Linha 2: resumo com raridade e PH
        rar = h.get("raridade", "Comum")
        ph  = hab.CUSTO_PH_RARIDADE.get(rar, 1)
        l2 = tk.Frame(item, bg=cf)
        l2.pack(fill="x", padx=8, pady=(0, 6))
        tk.Label(l2,
            text=(f"{h.get('categoria','?')} · {h.get('tipo','?')}"
                  f" · {h.get('efeito_primario','?')}"
                  f"  [{rar} · {ph} PH]"),
            bg=cf, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(side="left")

        # Bind de seleção em todos os widgets exceto o botão deletar
        hh = h
        def _sel(e): self._selecionar(hh)
        item.bind("<Button-1>", _sel)
        for f in (l1, l2):
            f.bind("<Button-1>", _sel)
            for w in f.winfo_children():
                if isinstance(w, tk.Label):
                    w.bind("<Button-1>", _sel)

    def _selecionar(self, h):
        for w in self._painel_det.winfo_children():
            w.destroy()

        # Canvas com scroll direto no painel fixo
        canvas = tk.Canvas(self._painel_det, bg=COR_PAINEL,
            highlightthickness=0)
        sb = tk.Scrollbar(self._painel_det, orient="vertical",
            command=canvas.yview)
        frame = tk.Frame(canvas, bg=COR_PAINEL)
        frame.bind("<Configure>",
            lambda e: (canvas.configure(scrollregion=canvas.bbox("all")),
                       canvas.yview_moveto(0)))
        canvas.create_window((0, 0), window=frame, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        # Conteúdo do painel
        tk.Label(frame, text=h["nome"],
            bg=COR_PAINEL, fg=COR_DESTAQUE,
            font=FONTE_LABEL_B).pack(anchor="w", pady=(4, 2))
        tk.Frame(frame, bg=COR_BORDA, height=1).pack(fill="x", pady=2)

        rar = h.get("raridade", "Comum")
        ph  = hab.CUSTO_PH_RARIDADE.get(rar, 1)
        ph_gasto = hab.ph_total_equipadas()

        for chave, val in [
            ("Tier",      h.get("tier")),
            ("Raridade",  f"{rar}  ({ph} PH)"),
            ("Categoria", h.get("categoria")),
            ("Tipo",      h.get("tipo")),
            ("Origem",    h.get("origem")),
            ("Escola",    h.get("escola") or "—"),
            ("Recurso",   f"{h.get('recurso')} ({h.get('custo_recurso',0)})"),
            ("Alcance",   f"{h.get('alcance')} [{h.get('unidade_distancia','Tiles')}]"),
            ("Área",      h.get("area")),
            ("Poder",     h.get("poder")),
            ("Ef. Prim.", h.get("efeito_primario")),
            ("Ef. Sec.",  h.get("efeito_secundario")),
            ("Pts PCn",   f"{h.get('pontos_usados',0)}/{h.get('pontos_max',0)}"),
            ("PH gasto",  f"{ph_gasto}/88 total"),
        ]:
            if val:
                row = tk.Frame(frame, bg=COR_PAINEL)
                row.pack(fill="x", pady=1)
                tk.Label(row, text=f"{chave}:", bg=COR_PAINEL,
                    fg=COR_TEXTO_DIM, font=FONTE_PEQUENA,
                    width=10, anchor="w").pack(side="left")
                tk.Label(row, text=str(val), bg=COR_PAINEL,
                    fg=COR_TEXTO, font=FONTE_PEQUENA,
                    wraplength=120, justify="left").pack(side="left")

        tk.Frame(frame, bg=COR_BORDA, height=1).pack(fill="x", pady=(6, 2))

        if h.get("tipo") == "Passiva":
            # Passiva: vincula a um slot ativo ocupado
            tk.Label(frame, text="Vincular ao slot ativo:",
                bg=COR_PAINEL, fg=COR_TEXTO_DIM,
                font=FONTE_PEQUENA).pack(anchor="w")
            todas = hab.listar_habilidades()
            ativas_eq = [x for x in todas
                         if x.get("equipada") and x.get("slot") is not None
                         and x.get("tipo") != "Passiva"]
            if ativas_eq:
                sf = tk.Frame(frame, bg=COR_PAINEL)
                sf.pack(fill="x", pady=4)
                for at in ativas_eq:
                    botao(sf, f"[{at['slot']+1}] {at['nome'][:8]}",
                        lambda aid=at["id"], hid=h["id"]: self._equipar_passiva(hid, aid),
                        largura=16).pack(fill="x", pady=1)
            else:
                tk.Label(frame, text="Nenhuma ativa equipada ainda.",
                    bg=COR_PAINEL, fg=COR_TEXTO_DIM,
                    font=FONTE_PEQUENA).pack(anchor="w")
        else:
            # Ativa: escolhe slot 1-12
            tk.Label(frame, text="Equipar no slot:",
                bg=COR_PAINEL, fg=COR_TEXTO_DIM,
                font=FONTE_PEQUENA).pack(anchor="w")
            sf = tk.Frame(frame, bg=COR_PAINEL)
            sf.pack(fill="x", pady=4)
            # 2 linhas de 6
            for linha in range(2):
                row = tk.Frame(sf, bg=COR_PAINEL)
                row.pack(fill="x", pady=1)
                for col in range(6):
                    i = linha * 6 + col
                    botao(row, str(i+1),
                        lambda s=i, hid=h["id"]: self._equipar(hid, s),
                        largura=4).pack(side="left", padx=1)

        tk.Frame(frame, bg=COR_BORDA, height=1).pack(fill="x", pady=(2, 4))
        if h.get("equipada"):
            botao(frame, "✕ Desequipar",
                lambda hid=h["id"]: self._desequipar(hid),
                largura=18).pack(fill="x", pady=(0, 4))

    def _equipar(self, hid, slot):
        hab.equipar_habilidade(hid, slot)
        self._atualizar_lista()
        self._atualizar_slots()
        messagebox.showinfo("Equipado",
            f"Habilidade equipada no slot {slot+1}.")

    def _equipar_passiva(self, hid_passiva, hid_ativa):
        hab.equipar_passiva(hid_passiva, hid_ativa)
        self._atualizar_lista()
        self._atualizar_slots()
        messagebox.showinfo("Passiva vinculada",
            "Passiva vinculada à habilidade ativa.")

    def _desequipar(self, hid):
        hab.desequipar_habilidade(hid)
        self._atualizar_lista()
        self._atualizar_slots()

    def _deletar(self, hid):
        if messagebox.askyesno("Confirmar", "Deletar esta habilidade?"):
            hab.deletar_habilidade(hid)
            for w in self._painel_det.winfo_children():
                w.destroy()
            tk.Label(self._painel_det,
                text="Selecione uma\nhabilidade",
                bg=COR_PAINEL, fg=COR_TEXTO_DIM,
                font=FONTE_PEQUENA).pack(expand=True)
            self._atualizar_lista()
            self._atualizar_slots()

    def _atualizar_slots(self):
        self._slot_img_refs = []   # evita GC das imagens
        todas = hab.listar_habilidades()
        equipadas = {h["slot"]: h for h in todas
                     if h.get("equipada") and h.get("slot") is not None
                     and h.get("tipo") != "Passiva"}
        passivas  = {h.get("passiva_slot"): h for h in todas
                     if h.get("equipada") and h.get("passiva_slot") is not None
                     and h.get("tipo") == "Passiva"}

        for i, frm in enumerate(self._slot_frames):
            for w in frm.winfo_children():
                w.destroy()
            if i in equipadas:
                h = equipadas[i]
                frm.config(bg=COR_SLOT_CHEIO, highlightbackground=COR_VERDE)
                img_path = h.get("imagem_path")
                img_ok = False
                if img_path and os.path.isfile(img_path):
                    try:
                        from PIL import Image as _Img, ImageTk
                        pil = _Img.open(img_path).resize((64, 64), _Img.LANCZOS)
                        tk_img = ImageTk.PhotoImage(pil)
                        self._slot_img_refs.append(tk_img)
                        tk.Label(frm, image=tk_img, bg=COR_SLOT_CHEIO).pack(expand=True)
                        img_ok = True
                    except Exception:
                        pass
                if not img_ok:
                    tk.Label(frm, text=f"[{i+1}]",
                        bg=COR_SLOT_CHEIO, fg=COR_VERDE,
                        font=FONTE_SLOT).pack()
                    nome_curto = h["nome"][:8] + ("…" if len(h["nome"]) > 8 else "")
                    tk.Label(frm, text=nome_curto,
                        bg=COR_SLOT_CHEIO, fg=COR_TEXTO,
                        font=FONTE_SLOT, wraplength=60).pack()
            else:
                frm.config(bg=COR_SLOT_VAZIO, highlightbackground=COR_BORDA)
                tk.Label(frm, text=f"[{i+1}]\nVazio",
                    bg=COR_SLOT_VAZIO, fg="#333355",
                    font=FONTE_SLOT).pack(expand=True)

        # Atualiza sub-slots de passiva
        for i, frm in enumerate(self._passiva_frames):
            for w in frm.winfo_children():
                w.destroy()
            if i in passivas:
                hp = passivas[i]
                frm.config(bg=COR_PE, highlightbackground=COR_PE)
                nome = hp["nome"][:9] + ("…" if len(hp["nome"]) > 9 else "")
                tk.Label(frm, text=nome, bg=COR_PE, fg=COR_FUNDO,
                    font=("Courier New", 6)).pack(expand=True)
            elif i in equipadas:
                # Slot ativo ocupado mas sem passiva → indica disponível
                frm.config(bg=COR_SLOT_VAZIO, highlightbackground=COR_BORDA)
                tk.Label(frm, text="+ passiva", bg=COR_SLOT_VAZIO,
                    fg=COR_VERDE, font=("Courier New", 6)).pack(expand=True)
            else:
                frm.config(bg=COR_SLOT_VAZIO, highlightbackground=COR_BORDA)
                tk.Label(frm, text="passiva", bg=COR_SLOT_VAZIO,
                    fg="#333355", font=("Courier New", 6)).pack(expand=True)


# ============================================================
class BarraSlots(tk.Frame):
    def __init__(self, pai, ao_usar_skill):
        super().__init__(pai, bg=COR_FUNDO)
        self._ao_usar = ao_usar_skill
        self._slots = hab.habilidades_equipadas()
        self._img_refs = []   # evita garbage collection das imagens
        self._construir()

    def _construir(self):
        for i in range(NUM_SLOTS):
            h = next((x for x in self._slots if x["slot"] == i), None)
            self._criar_slot(i, h)

    def _criar_slot(self, idx, h):
        if h:
            cor    = COR_SLOT_CHEIO
            hlight = COR_PS if h.get("categoria") == "Física" else COR_PE
            cmd    = lambda hh=h: self._ao_usar(hh)
        else:
            cor    = COR_SLOT_VAZIO
            hlight = COR_BORDA
            cmd    = None

        frm = tk.Frame(self, bg=cor, width=64, height=64,
            highlightthickness=2, highlightbackground=hlight)
        frm.pack(side="left", padx=4)
        frm.pack_propagate(False)

        if h:
            img_path = h.get("imagem_path")
            img_carregada = False

            # Tenta carregar imagem WebP
            if img_path and os.path.isfile(img_path):
                try:
                    from PIL import Image as _Img, ImageTk
                    pil_img = _Img.open(img_path).resize((64, 64), _Img.LANCZOS)
                    tk_img  = ImageTk.PhotoImage(pil_img)
                    self._img_refs.append(tk_img)   # mantém referência
                    lbl = tk.Label(frm, image=tk_img, bg=cor, cursor="hand2")
                    lbl.pack(expand=True)
                    img_carregada = True
                except Exception:
                    pass   # sem Pillow ou arquivo inválido → fallback texto

            if not img_carregada:
                texto = h["nome"][:8] + ("…" if len(h["nome"]) > 8 else "")
                lbl = tk.Label(frm, text=texto, bg=cor,
                    fg=COR_TEXTO, font=FONTE_SLOT,
                    wraplength=72, cursor="hand2")
                lbl.pack(expand=True)
                tk.Label(frm, text=h.get("efeito_primario","")[:10],
                    bg=cor, fg=COR_TEXTO_DIM,
                    font=FONTE_SLOT).pack()

            frm.bind("<Button-1>", lambda e, c=cmd: c())
            lbl.bind("<Button-1>", lambda e, c=cmd: c())
            frm.bind("<Enter>", lambda e, s=frm: s.config(bg=COR_BORDA))
            frm.bind("<Leave>", lambda e, s=frm, c=cor: s.config(bg=c))
        else:
            tk.Label(frm, text=f"[{idx+1}]", bg=cor,
                fg="#333355", font=FONTE_SLOT).pack(expand=True)


# ============================================================
class TelaBatalha(tk.Frame):
    def __init__(self, master, jogador, inimigo):
        super().__init__(master, bg=COR_FUNDO)
        self.jogador = jogador
        self.inimigo = inimigo
        self._construir()

    def _construir(self):
        tk.Label(self, text="⚔  BATALHA  ⚔",
            bg=COR_FUNDO, fg=COR_DESTAQUE,
            font=FONTE_TITULO).pack(pady=(12, 6))

        arena = tk.Frame(self, bg=COR_FUNDO)
        arena.pack(fill="both", expand=True, padx=16, pady=4)

        fj = tk.Frame(arena, bg=COR_PAINEL, padx=12, pady=12)
        fj.pack(side="left", fill="y")
        self.painel_jogador = PainelPersonagem(fj, self.jogador, "esq")
        self.painel_jogador.pack()

        flog = tk.Frame(arena, bg=COR_PAINEL, padx=8, pady=8)
        flog.pack(side="left", fill="both", expand=True, padx=8)
        tk.Label(flog, text="LOG DE BATALHA",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack()
        self.log = tk.Text(flog, bg=COR_LOG_FUNDO, fg=COR_TEXTO,
            font=FONTE_LOG, relief="flat", state="disabled",
            wrap="word", width=36, height=22, highlightthickness=0)
        self.log.pack(fill="both", expand=True, pady=(4, 0))
        for tag, cor in [
            ("critico","#ff4444"), ("normal","#ffaa44"),
            ("mitigado","#88ccff"), ("bloqueio","#88ff88"),
            ("contra","#ff88ff"), ("sistema",COR_TEXTO_DIM),
            ("turno",COR_DESTAQUE), ("skill",COR_VERDE),
        ]:
            self.log.tag_config(tag, foreground=cor)

        fi = tk.Frame(arena, bg=COR_PAINEL, padx=12, pady=12)
        fi.pack(side="left", fill="y")
        self.painel_inimigo = PainelPersonagem(fi, self.inimigo, "dir")
        self.painel_inimigo.pack()

        # Barra inferior
        barra = tk.Frame(self, bg=COR_FUNDO)
        barra.pack(fill="x", pady=8)

        BarraSlots(barra, self._usar_skill).pack(side="left", padx=(12, 0))

        btns = tk.Frame(barra, bg=COR_FUNDO)
        btns.pack(side="right", padx=12)
        botao(btns, "Ataque Físico",
            lambda: self._turno("fisico"), largura=14).pack(
            side="left", padx=4)
        botao(btns, "Ataque Espiritual",
            lambda: self._turno("espiritual"), largura=16).pack(
            side="left", padx=4)
        self.btn_novo = botao(btns, "Nova Batalha",
            self._nova_batalha, largura=12)
        self.btn_novo.pack(side="left", padx=4)
        self.btn_novo.config(state="disabled")

        self.turno = 1
        self._log("=== BATALHA INICIADA ===\n", "turno")
        self._log(f"{self.jogador['nome']} vs "
                  f"{self.inimigo['nome']}\n\n", "sistema")

    def _log(self, texto, tag=""):
        self.log.config(state="normal")
        if tag:
            self.log.insert("end", texto, tag)
        else:
            self.log.insert("end", texto)
        self.log.see("end")
        self.log.config(state="disabled")

    def _turno(self, tipo, fator=1.0, prefixo=""):
        self._log(f"--- Turno {self.turno} ---\n", "turno")
        if prefixo:
            self._log(prefixo, "skill")
        self._atacar(self.jogador, self.inimigo, tipo, fator)
        if self.inimigo["recursos"]["pv"] == 0:
            self._encerrar(self.jogador)
            return
        tipo_ia = random.choice(["fisico", "espiritual"])
        self._log(f"\n{self.inimigo['nome']} responde:\n", "sistema")
        self._atacar(self.inimigo, self.jogador, tipo_ia)
        if self.jogador["recursos"]["pv"] == 0:
            self._encerrar(self.inimigo)
            return
        self.turno += 1
        self._log("\n")
        self.painel_jogador.atualizar_recursos()
        self.painel_inimigo.atualizar_recursos()

    def _usar_skill(self, h):
        recurso = h.get("recurso", "PS")
        custo   = int(h.get("custo_recurso", 0))
        r = self.jogador["recursos"]
        chave = recurso.lower()
        if chave in r and r[chave] < custo:
            self._log(
                f"✖ {recurso} insuficiente "
                f"({r[chave]}/{custo})!\n", "sistema")
            return
        if chave in r:
            r[chave] = max(0, r[chave] - custo)
        # Atualiza painel imediatamente para refletir o custo
        self.painel_jogador.atualizar_recursos()

        cat = h.get("categoria", "Física")
        tipo = "fisico" if cat == "Física" else "espiritual"
        pct = {"Fraco (50%)":50,"Normal (100%)":100,
               "Forte (150%)":150,"Muito forte (200%)":200}.get(
            h.get("poder","Normal (100%)"), 100)
        fator_real = 1.0 + pct / 100.0   # base + bônus%
        self._turno(tipo, fator_real,
            prefixo=f"✦ {self.jogador['nome']} usa '{h['nome']}'! "
                    f"(-{custo} {recurso})\n")

    def _atacar(self, agressor, alvo, tipo, fator=1.0):
        res = resolver_ataque(agressor, alvo, tipo, fator)
        tl  = "Físico" if tipo == "fisico" else "Espiritual"
        tags = {"dano_critico":"critico","dano_normal":"normal",
                "dano_mitigado":"mitigado","bloqueio":"bloqueio"}
        txts = {"dano_critico":"DANO CRÍTICO","dano_normal":"Dano Normal",
                "dano_mitigado":"Dano Mitigado","bloqueio":"Bloqueio"}
        fator_txt = f" +{int((fator-1)*100)}%" if fator != 1.0 else ""
        self._log(
            f"{agressor['nome']} [{tl}{fator_txt}]: "
            f"Atq {round(res['ataque'],2)} x Def {res['defesa']} "
            f"({res['diferenca_pct']:+.0f}%) → "
            f"{txts.get(res['resultado'])}\n",
            tags.get(res["resultado"], "sistema"))
        if res["resultado"] != "bloqueio":
            dano = int(res["ataque"])   # fator já aplicado no ataque
            for ev in aplicar_dano(alvo, dano,
                    direto=res["ataque_oportunidade"])["eventos"]:
                self._log(f"  {ev}\n", "sistema")
        if res["contra_ataque"]:
            self._log(f"  ↩ {alvo['nome']} contra-ataca!\n", "contra")
            c = resolver_ataque(alvo, agressor, tipo)
            self._log(
                f"  {alvo['nome']}: Atq {c['ataque']} x "
                f"Def {c['defesa']} → {txts.get(c['resultado'])}\n",
                tags.get(c["resultado"], "sistema"))
            if c["resultado"] != "bloqueio":
                for ev in aplicar_dano(agressor, int(c["ataque"]),
                        direto=c["ataque_oportunidade"])["eventos"]:
                    self._log(f"  {ev}\n", "sistema")

    def _encerrar(self, vencedor):
        self._log(f"\n{'='*28}\n", "turno")
        self._log(f"  {vencedor['nome'].upper()} VENCEU!\n", "turno")
        self._log(f"{'='*28}\n", "turno")
        self.painel_jogador.atualizar_recursos()
        self.painel_inimigo.atualizar_recursos()
        self.btn_novo.config(state="normal")

    def _nova_batalha(self):
        self.master.mostrar_menu()


# ============================================================
# ============================================================
# CONSTRUTOR DE PERSONAGEM DE LINHAGEM (simplificado)
# ============================================================
class TelaConstruторLinhagem(tk.Frame):
    def __init__(self, master, pid_editar=None):
        super().__init__(master, bg=COR_FUNDO)
        self._p    = pl.buscar_personagem(pid_editar) or pl.personagem_vazio()
        self._vars = {}
        self._imagem_origem = None
        self._construir()

    def _construir(self):
        cab = tk.Frame(self, bg=COR_FUNDO)
        cab.pack(fill="x", padx=20, pady=(16,4))
        tk.Label(cab, text="👤  CONSTRUTOR DE PERSONAGEM DE LINHAGEM",
            bg=COR_FUNDO, fg=COR_DESTAQUE, font=FONTE_TITULO).pack(side="left")
        botao(cab, "← Menu", self.master.mostrar_menu, largura=10).pack(side="right")
        tk.Frame(self, bg=COR_BORDA, height=1).pack(fill="x", padx=20)

        corpo = tk.Frame(self, bg=COR_FUNDO)
        corpo.pack(fill="both", expand=True, padx=20, pady=8)

        col_esq = tk.Frame(corpo, bg=COR_PAINEL, padx=14, pady=10)
        col_esq.pack(side="left", fill="both", expand=True)
        cont, self._form = scrollframe(col_esq)
        cont.pack(fill="both", expand=True)
        self._construir_form()

        col_dir = tk.Frame(corpo, bg=COR_PAINEL, padx=12, pady=8, width=250)
        col_dir.pack(side="right", fill="y", padx=(12,0))
        col_dir.pack_propagate(False)
        self._construir_ficha(col_dir)

        rod = tk.Frame(self, bg=COR_FUNDO)
        rod.pack(fill="x", padx=20, pady=8)
        botao(rod, "💾  Salvar Personagem", self._salvar, largura=22).pack(side="left")
        botao(rod, "📋  Ver Personagens",
            self.master.mostrar_inventario_linhagem, largura=22).pack(side="left", padx=8)

        self._popular()
        self._atualizar_ficha()

    def _construir_form(self):
        f = self._form

        # Imagem
        self._sec(f, "IMAGEM")
        frm_img = tk.Frame(f, bg=COR_PAINEL)
        frm_img.pack(fill="x", pady=4)
        self._lbl_img = tk.Label(frm_img, text="Nenhuma imagem selecionada",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA, anchor="w")
        self._lbl_img.pack(side="left", fill="x", expand=True)
        botao(frm_img, "📁", self._selecionar_imagem, largura=4).pack(side="right")
        if self._p.get("imagem_path"):
            self._lbl_img.config(text=os.path.basename(self._p["imagem_path"]), fg=COR_VERDE)
        separador(f)

        # Identificação
        self._sec(f, "IDENTIFICAÇÃO")
        self._txt(f, "Nome:", "nome")

        # Classe de linhagem
        tk.Label(f, text="Classe de Linhagem:",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(anchor="w", pady=(4,0))
        self._vars["classe"] = tk.StringVar(value=self._p.get("classe",""))
        dropdown(f, self._vars["classe"], pl.CLASSES_LINHAGEM, largura=24).pack(fill="x", pady=4)
        self._vars["classe"].trace_add("write", lambda *a: self._atualizar_ficha())

        self._txt(f, "Título / Classe:", "titulo")
        self._txt(f, "Descrição:", "descricao")
        separador(f)

        # Raridade
        self._sec(f, "RARIDADE")
        self._vars["raridade"] = tk.StringVar(value=self._p.get("raridade","D"))
        for grau, info in pl.RARIDADES.items():
            pct    = info["bonus_pct"]
            max_a  = info["max_atributos"]
            txt    = (f"{info['label']}  "
                      f"({info['custo_pl']} PL · +{pct}% · "
                      f"{max_a} atr.)")
            tk.Radiobutton(f, text=txt,
                variable=self._vars["raridade"], value=grau,
                bg=COR_PAINEL, fg=COR_TEXTO, selectcolor=COR_BORDA,
                activebackground=COR_PAINEL, font=FONTE_PEQUENA,
                command=self._ao_mudar_raridade).pack(anchor="w")
        separador(f)

        # Atributos que recebem bônus
        self._sec(f, "ATRIBUTOS COM BÔNUS")
        tk.Label(f, text="(Cosmo é automático — escolha os atributos adicionais)",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(anchor="w")
        self._lbl_limite_atr = tk.Label(f, text="",
            bg=COR_PAINEL, fg=COR_DESTAQUE, font=FONTE_PEQUENA)
        self._lbl_limite_atr.pack(anchor="w", pady=(2,4))

        self._vars_atributos = {}
        frm_atrs = tk.Frame(f, bg=COR_PAINEL)
        frm_atrs.pack(fill="x")
        for atr in pl.ATRIBUTOS_BONUS:
            var = tk.BooleanVar(value=(atr in self._p.get("atributos_bonus",[])))
            self._vars_atributos[atr] = var
            tk.Checkbutton(frm_atrs, text=atr,
                variable=var, bg=COR_PAINEL, fg=COR_TEXTO,
                selectcolor=COR_BORDA, activebackground=COR_PAINEL,
                font=FONTE_PEQUENA,
                command=self._ao_mudar_atributos).pack(anchor="w")
        separador(f)

        # Habilidades vinculadas
        self._sec(f, "HABILIDADES VINCULADAS")
        self._frm_habs = tk.Frame(f, bg=COR_PAINEL)
        self._frm_habs.pack(fill="x")
        botao(f, "+ Vincular habilidade", self._add_habilidade, largura=22).pack(anchor="w", pady=4)
        self._atualizar_limite()

    def _sec(self, pai, texto):
        tk.Label(pai, text=texto, bg=COR_PAINEL,
            fg=COR_DESTAQUE, font=FONTE_PEQUENA).pack(anchor="w", pady=(6,2))

    def _txt(self, pai, rotulo, chave):
        tk.Label(pai, text=rotulo, bg=COR_PAINEL,
            fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(anchor="w")
        self._vars[chave] = tk.StringVar(value=self._p.get(chave,""))
        e = campo(pai, largura=30)
        e.config(textvariable=self._vars[chave])
        e.pack(fill="x", pady=(0,4))
        self._vars[chave].trace_add("write", lambda *a: self._atualizar_ficha())

    def _popular(self):
        for chave in ("nome","titulo","descricao","classe"):
            v = self._vars.get(chave)
            if v: v.set(self._p.get(chave,""))
        for h in self._p.get("habilidades",[]):
            self._renderizar_hab_item(h)

    def _ao_mudar_raridade(self):
        self._atualizar_limite()
        self._ao_mudar_atributos()
        self._atualizar_ficha()

    def _atualizar_limite(self):
        rar   = self._vars.get("raridade", tk.StringVar(value="D")).get()
        info  = pl.RARIDADES.get(rar,{})
        pct   = info.get("bonus_pct",1)
        maxat = info.get("max_atributos",1)
        self._lbl_limite_atr.config(
            text=f"Limite: {maxat} atributo(s)  ·  +{pct}% por atributo  ·  Cosmo: +{pct}% automático")

    def _ao_mudar_atributos(self):
        rar   = self._vars.get("raridade", tk.StringVar(value="D")).get()
        maxat = pl.RARIDADES.get(rar,{}).get("max_atributos",1)
        selecionados = [a for a, v in self._vars_atributos.items() if v.get()]
        if len(selecionados) > maxat:
            # Desmarca o último
            excesso = selecionados[maxat:]
            for a in excesso:
                self._vars_atributos[a].set(False)
        self._atualizar_ficha()

    def _add_habilidade(self):
        todas = hab.listar_habilidades()
        popup = tk.Toplevel(self)
        popup.title("Vincular Habilidade")
        popup.configure(bg=COR_FUNDO)
        popup.geometry("400x460")
        popup.grab_set()
        tk.Label(popup, text="Selecione a habilidade:",
            bg=COR_FUNDO, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(anchor="w", padx=16, pady=(12,4))
        cont, lista = scrollframe(tk.Frame(popup, bg=COR_FUNDO))
        cont.pack(fill="both", expand=True, padx=16, pady=4)
        def _vincular(hid):
            if hid not in self._p["habilidades"]:
                self._p["habilidades"].append(hid)
                self._renderizar_hab_item(hid)
                self._atualizar_ficha()
            popup.destroy()
        if not todas:
            tk.Label(lista, text="Nenhuma habilidade criada.",
                bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(pady=20)
        else:
            for h in todas:
                txt = f"{h['nome']}  [{h.get('raridade','?')} · {h.get('tipo','?')}]"
                botao(lista, txt, lambda hid=h["id"]: _vincular(hid), largura=38).pack(fill="x", pady=2)

    def _renderizar_hab_item(self, hid):
        todas = {h["id"]: h for h in hab.listar_habilidades()}
        h     = todas.get(hid)
        nome  = h["nome"] if h else f"[{hid}]"
        frm   = tk.Frame(self._frm_habs, bg=COR_ENTRADA,
            highlightthickness=1, highlightbackground=COR_BORDA)
        frm.pack(fill="x", pady=1)
        tk.Label(frm, text=f"⚔ {nome}", bg=COR_ENTRADA, fg=COR_TEXTO,
            font=FONTE_PEQUENA).pack(side="left", padx=8, pady=3)
        def _rem(hh=hid, ff=frm):
            ff.destroy()
            if hh in self._p["habilidades"]:
                self._p["habilidades"].remove(hh)
            self._atualizar_ficha()
        tk.Button(frm, text="✕", command=_rem,
            bg="#3a0a0a", fg="#ff6666", relief="flat",
            font=FONTE_PEQUENA, cursor="hand2", bd=0).pack(side="right", padx=4)

    def _selecionar_imagem(self):
        from tkinter import filedialog
        path = filedialog.askopenfilename(
            title="Selecionar imagem do personagem",
            filetypes=[("Imagens","*.png *.jpg *.jpeg *.PNG *.JPG *.JPEG")])
        if not path: return
        self._imagem_origem = path
        self._lbl_img.config(text=os.path.basename(path), fg=COR_VERDE)

    def _construir_ficha(self, pai):
        tk.Label(pai, text="FICHA", bg=COR_PAINEL, fg=COR_DESTAQUE,
            font=FONTE_LABEL_B).pack(pady=(8,4))
        separador(pai)
        self._ficha_txt = tk.Text(pai, bg=COR_ENTRADA, fg=COR_TEXTO,
            font=FONTE_PEQUENA, relief="flat", state="disabled",
            wrap="word", width=28, height=32, highlightthickness=0)
        self._ficha_txt.pack(fill="both", expand=True)

    def _atualizar_ficha(self, *_):
        p   = self._coletar()
        rar = p.get("raridade","D")
        info= pl.RARIDADES.get(rar,{})
        pct = info.get("bonus_pct",1)
        atrs= p.get("atributos_bonus",[])
        bonus = {"Cosmo": pct, **{a: pct for a in atrs}}
        linhas = [
            f"Nome:    {p.get('nome','—') or '—'}",
            f"Título:  {p.get('titulo','—') or '—'}",
            f"Classe:  {p.get('classe','—') or '—'}",
            f"Raridade:{info.get('label',rar)}",
            f"Custo:   {info.get('custo_pl',0)} PL",
            "",
            "BÔNUS:",
            f"  Cosmo: +{pct}% (automático)",
        ]
        for a in atrs:
            linhas.append(f"  {a}: +{pct}%")
        habs = p.get("habilidades",[])
        if habs:
            linhas += ["", f"HABILIDADES ({len(habs)}):"]
            todas = {h["id"]: h for h in hab.listar_habilidades()}
            for hid in habs:
                h = todas.get(hid)
                linhas.append(f"  ⚔ {h['nome'] if h else hid}")
        self._ficha_txt.config(state="normal")
        self._ficha_txt.delete("1.0","end")
        self._ficha_txt.insert("1.0","\n".join(linhas))
        self._ficha_txt.config(state="disabled")

    def _coletar(self) -> dict:
        for chave in ("nome","titulo","descricao","classe"):
            v = self._vars.get(chave)
            if v: self._p[chave] = v.get().strip()
        self._p["raridade"] = self._vars.get("raridade", tk.StringVar(value="D")).get()
        self._p["atributos_bonus"] = [a for a, v in self._vars_atributos.items() if v.get()]
        return self._p

    def _salvar(self):
        p = self._coletar()
        # Salva imagem se selecionada
        if self._imagem_origem:
            try:
                from data_paths import PASTA_IMAGENS_PERS
                from PIL import Image as _Img
                import shutil
                os.makedirs(PASTA_IMAGENS_PERS, exist_ok=True)
                nome_img = f"{p.get('nome','personagem').replace(' ','_')}_{int(__import__('time').time())}.webp"
                dest = os.path.join(PASTA_IMAGENS_PERS, nome_img)
                img = _Img.open(self._imagem_origem).convert("RGBA")
                img = img.resize((128,128), _Img.LANCZOS)
                img.save(dest, "WEBP")
                p["imagem_path"] = dest
            except Exception as e:
                pass
        valido, msg = pl.personagem_valido(p)
        if not valido:
            messagebox.showerror("Inválido", msg)
            return
        pid = pl.salvar_personagem(p)
        messagebox.showinfo("Salvo", f"Personagem '{p['nome']}' salvo  (ID: {pid}).")


# ============================================================
# CONSTRUTOR DE LINHAGEM
# ============================================================
class TelaConstrutorLinhagem(tk.Frame):
    def __init__(self, master, lid_editar=None):
        super().__init__(master, bg=COR_FUNDO)
        self._lin  = lin_mod.buscar_linhagem(lid_editar) or lin_mod.linhagem_vazia()
        self._vars = {}
        self._construir()

    def _construir(self):
        cab = tk.Frame(self, bg=COR_FUNDO)
        cab.pack(fill="x", padx=20, pady=(16,4))
        tk.Label(cab, text="🌿  CONSTRUTOR DE LINHAGEM",
            bg=COR_FUNDO, fg=COR_DESTAQUE, font=FONTE_TITULO).pack(side="left")
        botao(cab, "← Menu", self.master.mostrar_menu, largura=10).pack(side="right")
        tk.Frame(self, bg=COR_BORDA, height=1).pack(fill="x", padx=20)

        corpo = tk.Frame(self, bg=COR_FUNDO)
        corpo.pack(fill="both", expand=True, padx=20, pady=8)

        col_esq = tk.Frame(corpo, bg=COR_PAINEL, padx=14, pady=10)
        col_esq.pack(side="left", fill="both", expand=True)
        cont, self._form = scrollframe(col_esq)
        cont.pack(fill="both", expand=True)
        self._construir_form()

        col_dir = tk.Frame(corpo, bg=COR_PAINEL, padx=12, pady=8, width=280)
        col_dir.pack(side="right", fill="y", padx=(12,0))
        col_dir.pack_propagate(False)
        self._construir_resumo(col_dir)

        rod = tk.Frame(self, bg=COR_FUNDO)
        rod.pack(fill="x", padx=20, pady=8)
        botao(rod, "💾  Salvar Linhagem", self._salvar, largura=22).pack(side="left")
        botao(rod, "📋  Ver Linhagens",
            self.master.mostrar_inventario_lin, largura=22).pack(side="left", padx=8)

        self._popular()
        self._atualizar_resumo()

    # ── Formulário ───────────────────────────────────────
    def _construir_form(self):
        f = self._form

        # Identificação da linhagem
        self._sec(f, "IDENTIFICAÇÃO DA LINHAGEM")
        self._txt(f, "Nome:", "nome")
        self._txt(f, "Descrição:", "descricao")
        separador(f)

        # Personagem base
        self._sec(f, "PERSONAGEM BASE")
        tk.Label(f, text="O personagem principal desta linhagem:",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(anchor="w")
        self._vars["base_nome"] = tk.StringVar(value=
            self._lin.get("personagem_base_nome","—"))
        self._vars["base_id"]   = tk.StringVar(value=
            self._lin.get("personagem_base_id",""))
        frm_base = tk.Frame(f, bg=COR_PAINEL)
        frm_base.pack(fill="x", pady=4)
        tk.Label(frm_base, textvariable=self._vars["base_nome"],
            bg=COR_ENTRADA, fg=COR_VERDE, font=FONTE_PEQUENA,
            width=22, anchor="w").pack(side="left", fill="x", expand=True)
        botao(frm_base, "↺", lambda: self._escolher_personagem(
            self._vars["base_nome"], self._vars["base_id"],
            callback=self._atualizar_resumo), largura=3).pack(side="left", padx=4)

        # Painel de bônus do personagem base (atualiza quando escolher)
        self._frm_bonus_base = tk.Frame(f, bg=COR_PAINEL)
        self._frm_bonus_base.pack(fill="x")
        separador(f)

        # Relações
        self._frm_relacoes = {}
        self._vars_relacoes = {}  # tipo → lista de {id_var, nome_var}
        for tipo in lin_mod.TIPOS_RELACAO:
            self._sec(f, tipo.upper())
            frm_t = tk.Frame(f, bg=COR_PAINEL)
            frm_t.pack(fill="x")
            self._frm_relacoes[tipo] = frm_t
            self._vars_relacoes[tipo] = []

            # Flag exclusivas
            var_exc = tk.BooleanVar(value=
                self._lin["relacoes"][tipo].get("exclusivas", True))
            tk.Checkbutton(f,
                text="Opções exclusivas entre si (jogador escolhe apenas 1)",
                variable=var_exc,
                bg=COR_PAINEL, fg=COR_TEXTO, selectcolor=COR_BORDA,
                activebackground=COR_PAINEL, font=FONTE_PEQUENA,
                command=self._atualizar_resumo).pack(anchor="w")
            # Armazena para sincronizar
            var_exc._tipo = tipo
            var_exc.trace_add("write", lambda *a, t=tipo, v=var_exc:
                self._lin["relacoes"][t].update({"exclusivas": v.get()}) or
                self._atualizar_resumo())

            botao(f, f"+ Adicionar {tipo}",
                lambda t=tipo: self._add_opcao_relacao(t),
                largura=24).pack(anchor="w", pady=(2,6))

    def _sec(self, pai, texto):
        tk.Label(pai, text=texto, bg=COR_PAINEL,
            fg=COR_DESTAQUE, font=FONTE_PEQUENA).pack(anchor="w", pady=(6,2))

    def _txt(self, pai, rotulo, chave):
        tk.Label(pai, text=rotulo, bg=COR_PAINEL,
            fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(anchor="w")
        self._vars[chave] = tk.StringVar(value=self._lin.get(chave,""))
        e = campo(pai, largura=30)
        e.config(textvariable=self._vars[chave])
        e.pack(fill="x", pady=(0,4))
        self._vars[chave].trace_add("write", lambda *a: self._atualizar_resumo())

    def _popular(self):
        for chave in ("nome","descricao"):
            v = self._vars.get(chave)
            if v: v.set(self._lin.get(chave,""))
        # Popula opções de relações existentes
        for tipo, rel in self._lin["relacoes"].items():
            for op in rel.get("opcoes",[]):
                self._add_opcao_relacao(tipo, dados=op)

    # ── Escolher personagem (popup) ───────────────────────
    def _escolher_personagem(self, var_nome, var_id, callback=None):
        personagens = pl.listar_personagens()
        popup = tk.Toplevel(self)
        popup.title("Escolher Personagem")
        popup.configure(bg=COR_FUNDO)
        popup.geometry("360x440")
        popup.grab_set()

        def _set(pid, nome):
            var_id.set(pid or "")
            var_nome.set(nome or "—")
            if callback: callback()
            popup.destroy()

        # Campo manual
        tk.Label(popup, text="Digitar nome manualmente:",
            bg=COR_FUNDO, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(
            anchor="w", padx=16, pady=(12,2))
        frm_m = tk.Frame(popup, bg=COR_FUNDO)
        frm_m.pack(fill="x", padx=16)
        ent = campo(frm_m, largura=22)
        ent.pack(side="left", fill="x", expand=True)
        botao(frm_m, "OK", lambda: _set("", ent.get().strip()), largura=5).pack(
            side="left", padx=4)

        tk.Frame(popup, bg=COR_BORDA, height=1).pack(fill="x", padx=16, pady=8)
        tk.Label(popup, text="Ou escolha da lista:",
            bg=COR_FUNDO, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(
            anchor="w", padx=16)

        cont, lista = scrollframe(tk.Frame(popup, bg=COR_FUNDO))
        cont.pack(fill="both", expand=True, padx=16, pady=4)

        botao(lista, "✕  Nenhum", lambda: _set("","—"), largura=32).pack(fill="x", pady=2)
        if not personagens:
            tk.Label(lista, text="Nenhum personagem criado.",
                bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(pady=12)
        else:
            for p in personagens:
                info = pl.RARIDADES.get(p["raridade"],{})
                pct  = info.get("bonus_pct",1)
                txt  = f"{p['nome']}  [{p['raridade']} · +{pct}%]"
                botao(lista, txt,
                    lambda pid=p["id"], pn=p["nome"]: _set(pid, pn),
                    largura=34).pack(fill="x", pady=2)

    # ── Opções de relação ─────────────────────────────────
    def _add_opcao_relacao(self, tipo, dados=None):
        op = dados or lin_mod.opcao_vazia()
        if dados is None:
            self._lin["relacoes"][tipo]["opcoes"].append(op)

        frm_t = self._frm_relacoes[tipo]
        frm   = tk.Frame(frm_t, bg=COR_ENTRADA,
            highlightthickness=1, highlightbackground=COR_BORDA)
        frm.pack(fill="x", pady=2)

        linha = tk.Frame(frm, bg=COR_ENTRADA)
        linha.pack(fill="x", padx=6, pady=4)

        var_nome = tk.StringVar(value=op.get("personagem_nome",""))
        var_id   = tk.StringVar(value=op.get("personagem_id","") or "")

        tk.Label(linha, textvariable=var_nome,
            bg=COR_ENTRADA, fg=COR_VERDE, font=FONTE_PEQUENA,
            width=16, anchor="w").pack(side="left")
        botao(linha, "↺",
            lambda vn=var_nome, vi=var_id: self._escolher_personagem(
                vn, vi, callback=lambda: self._sync_op(op, vn, vi)),
            largura=3).pack(side="left", padx=4)

        # Painel de bônus desta opção (atualiza ao escolher)
        frm_b = tk.Frame(frm, bg=COR_ENTRADA)
        frm_b.pack(fill="x", padx=6, pady=(0,4))
        op["_frm_bonus"] = frm_b  # referência para atualizar

        def _rem(ff=frm, oo=op):
            ff.destroy()
            try:
                self._lin["relacoes"][tipo]["opcoes"].remove(oo)
            except ValueError:
                pass
            self._atualizar_resumo()
        tk.Button(linha, text="✕", command=_rem,
            bg="#3a0a0a", fg="#ff6666", relief="flat",
            font=FONTE_PEQUENA, cursor="hand2", bd=0).pack(side="right")

        # Sincroniza vars com o dict da opção
        def _sync(vn=var_nome, vi=var_id, oo=op):
            oo["personagem_nome"] = vn.get()
            oo["personagem_id"]   = vi.get() or None
            self._renderizar_bonus_op(frm_b, oo.get("personagem_id"))
            self._atualizar_resumo()

        var_nome.trace_add("write", lambda *a: _sync())
        var_id.trace_add("write",   lambda *a: _sync())

        # Renderiza bônus inicial se já tem personagem
        if op.get("personagem_id"):
            self._renderizar_bonus_op(frm_b, op["personagem_id"])

    def _sync_op(self, op, var_nome, var_id):
        op["personagem_nome"] = var_nome.get()
        op["personagem_id"]   = var_id.get() or None
        frm_b = op.get("_frm_bonus")
        if frm_b:
            self._renderizar_bonus_op(frm_b, op["personagem_id"])
        self._atualizar_resumo()

    def _renderizar_bonus_op(self, frm_b, pid):
        """Exibe o bônus do personagem escolhido dentro do frame da opção."""
        for w in frm_b.winfo_children():
            w.destroy()
        if not pid:
            return
        p = pl.buscar_personagem(pid)
        if not p:
            return
        bonus = pl.calcular_bonus_total(p)
        pct   = pl.bonus_pct(p)
        rar   = p.get("raridade","D")
        txt   = f"[{rar} · +{pct}%]  " + "  ".join(
            f"+{pct}% {k}" for k in bonus)
        tk.Label(frm_b, text=txt, bg=COR_ENTRADA, fg=COR_VERDE,
            font=("Courier New",8)).pack(anchor="w")

    # ── Resumo lateral ────────────────────────────────────
    def _construir_resumo(self, pai):
        tk.Label(pai, text="RESUMO DA LINHAGEM",
            bg=COR_PAINEL, fg=COR_DESTAQUE, font=FONTE_LABEL_B).pack(pady=(8,4))
        separador(pai)
        self._resumo_txt = tk.Text(pai, bg=COR_ENTRADA, fg=COR_TEXTO,
            font=FONTE_PEQUENA, relief="flat", state="disabled",
            wrap="word", width=30, height=40, highlightthickness=0)
        self._resumo_txt.pack(fill="both", expand=True)

    def _atualizar_resumo(self, *_):
        lin  = self._coletar()
        bon  = lin_mod.bonus_consolidado(lin)
        pl_t = lin_mod.custo_pl_total(lin)

        linhas = [
            f"Nome: {lin.get('nome','—') or '—'}",
            f"Custo PL total: {pl_t} / 88",
            "",
            "BÔNUS CONSOLIDADO:",
        ]
        if bon:
            for k, v in sorted(bon.items()):
                linhas.append(f"  +{v:.0f}% {k}")
        else:
            linhas.append("  (nenhum personagem definido)")

        # Base
        base_pid = lin.get("personagem_base_id")
        base_p   = pl.buscar_personagem(base_pid) if base_pid else None
        linhas += ["", "PERSONAGEM BASE:"]
        if base_p:
            info = pl.RARIDADES.get(base_p["raridade"],{})
            linhas.append(f"  {base_p['nome']}  [{base_p['raridade']}]")
            linhas.append(f"  {info.get('custo_pl',0)} PL · +{info.get('bonus_pct',0)}% todos")
        else:
            nome_b = lin.get("personagem_base_nome","")
            linhas.append(f"  {nome_b or '—'}")

        # Relações
        for tipo, rel in lin["relacoes"].items():
            opcoes = rel.get("opcoes",[])
            if not opcoes:
                continue
            exc = "excl." if rel.get("exclusivas") else "livre"
            linhas += ["", f"{tipo.upper()} ({exc}):"]
            for op in opcoes:
                pid  = op.get("personagem_id")
                nome = op.get("personagem_nome") or pl.resolver_nome(pid,"—")
                p    = pl.buscar_personagem(pid) if pid else None
                if p:
                    pct  = pl.bonus_pct(p)
                    rar  = p.get("raridade","?")
                    linhas.append(f"  · {nome} [{rar} · +{pct}%]")
                else:
                    linhas.append(f"  · {nome}")

        self._resumo_txt.config(state="normal")
        self._resumo_txt.delete("1.0","end")
        self._resumo_txt.insert("1.0","\n".join(linhas))
        self._resumo_txt.config(state="disabled")

    # ── Coletar e salvar ─────────────────────────────────
    def _coletar(self) -> dict:
        for chave in ("nome","descricao"):
            v = self._vars.get(chave)
            if v: self._lin[chave] = v.get().strip()
        self._lin["personagem_base_id"]   = self._vars.get("base_id", tk.StringVar()).get() or None
        self._lin["personagem_base_nome"] = self._vars.get("base_nome", tk.StringVar()).get()
        return self._lin

    def _salvar(self):
        lin    = self._coletar()
        valido, msg = lin_mod.linhagem_valida(lin)
        if not valido:
            messagebox.showerror("Inválido", msg)
            return
        lid = lin_mod.salvar_linhagem(lin)
        messagebox.showinfo("Salvo", f"Linhagem '{lin['nome']}' salva  (ID: {lid}).")


# ============================================================
# INVENTÁRIO DE PERSONAGENS DE LINHAGEM
# ============================================================
class TelaInventarioLinhagem(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=COR_FUNDO)
        self._construir()

    def _construir(self):
        cab = tk.Frame(self, bg=COR_FUNDO)
        cab.pack(fill="x", padx=20, pady=(16,4))
        tk.Label(cab, text="👤  PERSONAGENS DE LINHAGEM",
            bg=COR_FUNDO, fg=COR_DESTAQUE, font=FONTE_TITULO).pack(side="left")
        botao(cab, "← Menu", self.master.mostrar_menu, largura=10).pack(side="right")
        tk.Frame(self, bg=COR_BORDA, height=1).pack(fill="x", padx=20)

        corpo = tk.Frame(self, bg=COR_FUNDO)
        corpo.pack(fill="both", expand=True, padx=20, pady=8)

        lista_outer = tk.Frame(corpo, bg=COR_PAINEL)
        lista_outer.pack(side="left", fill="both", expand=True)
        cont, self._lista = scrollframe(lista_outer)
        cont.pack(fill="both", expand=True)

        self._det = tk.Frame(corpo, bg=COR_PAINEL, padx=12, pady=8, width=300)
        self._det.pack(side="right", fill="y", padx=(12,0))
        self._det.pack_propagate(False)
        tk.Label(self._det, text="Selecione um\npersonagem",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(expand=True)

        rod = tk.Frame(self, bg=COR_FUNDO)
        rod.pack(fill="x", padx=20, pady=8)
        botao(rod, "👤 Novo Personagem",
            self.master.mostrar_construtor_linhagem, largura=22).pack(side="left")

        self._atualizar_lista()

    def _atualizar_lista(self):
        for w in self._lista.winfo_children():
            w.destroy()
        personagens = pl.listar_personagens()
        if not personagens:
            tk.Label(self._lista, text="Nenhum personagem criado.",
                bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(pady=20)
            return
        for p in personagens:
            self._criar_item(p)

    def _criar_item(self, p):
        info = pl.RARIDADES.get(p["raridade"],{})
        frm  = tk.Frame(self._lista, bg=COR_PAINEL,
            highlightthickness=1, highlightbackground=COR_BORDA, cursor="hand2")
        frm.pack(fill="x", pady=2, padx=2)

        l1 = tk.Frame(frm, bg=COR_PAINEL)
        l1.pack(fill="x", padx=8, pady=(6,1))
        tk.Label(l1, text=p["nome"], bg=COR_PAINEL, fg=COR_DESTAQUE,
            font=FONTE_LABEL_B).pack(side="left")
        tk.Label(l1, text=f"  {info.get('label',p['raridade'])}  |  {p.get('classe','')}",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(side="left")
        tk.Button(l1, text="🗑",
            command=lambda pid=p["id"]: self._deletar(pid),
            bg="#3a0a0a", fg="#ff6666", relief="flat",
            font=FONTE_PEQUENA, cursor="hand2", bd=0, padx=6, pady=2).pack(side="right")
        tk.Button(l1, text="✏",
            command=lambda pid=p["id"]: self.master.mostrar_construtor_linhagem(pid),
            bg=COR_BORDA, fg=COR_TEXTO, relief="flat",
            font=FONTE_PEQUENA, cursor="hand2", bd=0, padx=6, pady=2).pack(side="right", padx=4)

        l2 = tk.Frame(frm, bg=COR_PAINEL)
        l2.pack(fill="x", padx=8, pady=(0,6))
        pct  = info.get("bonus_pct",1)
        atrs = p.get("atributos_bonus",[])
        bon_txt = f"Cosmo +{pct}%" + (f" · " + " · ".join(f"{a} +{pct}%" for a in atrs) if atrs else "")
        tk.Label(l2, text=f"{info.get('custo_pl',0)} PL  ·  {bon_txt}",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(side="left")

        pp = p
        for w in (frm, l1, l2):
            w.bind("<Button-1>", lambda e, x=pp: self._selecionar(x))

    def _selecionar(self, p):
        for w in self._det.winfo_children():
            w.destroy()
        canvas = tk.Canvas(self._det, bg=COR_PAINEL, highlightthickness=0)
        sb     = tk.Scrollbar(self._det, orient="vertical", command=canvas.yview)
        frame  = tk.Frame(canvas, bg=COR_PAINEL)
        frame.bind("<Configure>", lambda e: (
            canvas.configure(scrollregion=canvas.bbox("all")),
            canvas.yview_moveto(0)))
        canvas.create_window((0,0), window=frame, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        info = pl.RARIDADES.get(p["raridade"],{})
        pct  = info.get("bonus_pct",1)
        bonus = pl.calcular_bonus_total(p)

        tk.Label(frame, text=p["nome"], bg=COR_PAINEL, fg=COR_DESTAQUE,
            font=FONTE_LABEL_B).pack(anchor="w", pady=(4,2))
        tk.Frame(frame, bg=COR_BORDA, height=1).pack(fill="x", pady=2)

        for chave, val in [
            ("Raridade", info.get("label",p["raridade"])),
            ("Título",   p.get("titulo") or "—"),
            ("Classe",   p.get("classe") or "—"),
            ("Custo PL", f"{info.get('custo_pl',0)} PL"),
        ]:
            row = tk.Frame(frame, bg=COR_PAINEL)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=f"{chave}:", bg=COR_PAINEL,
                fg=COR_TEXTO_DIM, font=FONTE_PEQUENA,
                width=10, anchor="w").pack(side="left")
            tk.Label(row, text=str(val), bg=COR_PAINEL,
                fg=COR_TEXTO, font=FONTE_PEQUENA).pack(side="left")

        tk.Label(frame, text="Bônus:", bg=COR_PAINEL, fg=COR_TEXTO_DIM,
            font=FONTE_PEQUENA).pack(anchor="w", pady=(6,2))
        for k, v in bonus.items():
            tk.Label(frame, text=f"  +{v}% {k}",
                bg=COR_PAINEL, fg=COR_VERDE, font=FONTE_PEQUENA).pack(anchor="w")

        habs = p.get("habilidades",[])
        if habs:
            tk.Label(frame, text=f"Habilidades ({len(habs)}):",
                bg=COR_PAINEL, fg=COR_TEXTO_DIM,
                font=FONTE_PEQUENA).pack(anchor="w", pady=(6,2))
            todas = {h["id"]: h for h in hab.listar_habilidades()}
            for hid in habs:
                h = todas.get(hid)
                tk.Label(frame, text=f"  ⚔ {h['nome'] if h else hid}",
                    bg=COR_PAINEL, fg=COR_TEXTO, font=FONTE_PEQUENA).pack(anchor="w")

    def _deletar(self, pid):
        if messagebox.askyesno("Confirmar","Deletar este personagem?"):
            pl.deletar_personagem(pid)
            for w in self._det.winfo_children():
                w.destroy()
            tk.Label(self._det, text="Selecione um\npersonagem",
                bg=COR_PAINEL, fg=COR_TEXTO_DIM,
                font=FONTE_PEQUENA).pack(expand=True)
            self._atualizar_lista()


# ============================================================
# INVENTÁRIO DE LINHAGENS
# ============================================================
class TelaInventarioLinhas(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=COR_FUNDO)
        self._construir()

    def _construir(self):
        cab = tk.Frame(self, bg=COR_FUNDO)
        cab.pack(fill="x", padx=20, pady=(16,4))
        tk.Label(cab, text="🌿  LINHAGENS",
            bg=COR_FUNDO, fg=COR_DESTAQUE, font=FONTE_TITULO).pack(side="left")
        botao(cab, "← Menu", self.master.mostrar_menu, largura=10).pack(side="right")
        tk.Frame(self, bg=COR_BORDA, height=1).pack(fill="x", padx=20)

        corpo = tk.Frame(self, bg=COR_FUNDO)
        corpo.pack(fill="both", expand=True, padx=20, pady=8)

        lista_outer = tk.Frame(corpo, bg=COR_PAINEL)
        lista_outer.pack(side="left", fill="both", expand=True)
        cont, self._lista = scrollframe(lista_outer)
        cont.pack(fill="both", expand=True)

        self._det = tk.Frame(corpo, bg=COR_PAINEL, padx=12, pady=8, width=300)
        self._det.pack(side="right", fill="y", padx=(12,0))
        self._det.pack_propagate(False)
        tk.Label(self._det, text="Selecione uma\nlinhagem",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(expand=True)

        rod = tk.Frame(self, bg=COR_FUNDO)
        rod.pack(fill="x", padx=20, pady=8)
        botao(rod, "🌿 Nova Linhagem",
            self.master.mostrar_construtor_lin, largura=22).pack(side="left")

        self._atualizar_lista()

    def _atualizar_lista(self):
        for w in self._lista.winfo_children():
            w.destroy()
        linhagens = lin_mod.listar_linhagens()
        if not linhagens:
            tk.Label(self._lista, text="Nenhuma linhagem criada.",
                bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(pady=20)
            return
        for lin in linhagens:
            self._criar_item(lin)

    def _criar_item(self, lin):
        frm = tk.Frame(self._lista, bg=COR_PAINEL,
            highlightthickness=1, highlightbackground=COR_BORDA, cursor="hand2")
        frm.pack(fill="x", pady=2, padx=2)
        l1 = tk.Frame(frm, bg=COR_PAINEL)
        l1.pack(fill="x", padx=8, pady=(6,1))
        tk.Label(l1, text=lin["nome"] or "—", bg=COR_PAINEL, fg=COR_DESTAQUE,
            font=FONTE_LABEL_B).pack(side="left")
        pl_t = lin_mod.custo_pl_total(lin)
        tk.Label(l1, text=f"  {pl_t} PL  |  ID: {lin['id']}",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(side="left")
        tk.Button(l1, text="🗑",
            command=lambda lid=lin["id"]: self._deletar(lid),
            bg="#3a0a0a", fg="#ff6666", relief="flat",
            font=FONTE_PEQUENA, cursor="hand2", bd=0, padx=6, pady=2).pack(side="right")
        tk.Button(l1, text="✏",
            command=lambda lid=lin["id"]: self.master.mostrar_construtor_lin(lid),
            bg=COR_BORDA, fg=COR_TEXTO, relief="flat",
            font=FONTE_PEQUENA, cursor="hand2", bd=0, padx=6, pady=2).pack(side="right", padx=4)
        ll = lin
        frm.bind("<Button-1>", lambda e, x=ll: self._selecionar(x))
        l1.bind("<Button-1>", lambda e, x=ll: self._selecionar(x))

    def _selecionar(self, lin):
        for w in self._det.winfo_children():
            w.destroy()
        bon  = lin_mod.bonus_consolidado(lin)
        pl_t = lin_mod.custo_pl_total(lin)
        tk.Label(self._det, text=lin["nome"] or "—",
            bg=COR_PAINEL, fg=COR_DESTAQUE, font=FONTE_LABEL_B).pack(anchor="w", pady=(4,2))
        tk.Frame(self._det, bg=COR_BORDA, height=1).pack(fill="x", pady=2)
        tk.Label(self._det, text=f"Custo PL total: {pl_t}",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(anchor="w")
        tk.Label(self._det, text="Bônus consolidado:",
            bg=COR_PAINEL, fg=COR_TEXTO_DIM, font=FONTE_PEQUENA).pack(anchor="w", pady=(6,2))
        for k, v in sorted(bon.items()):
            tk.Label(self._det, text=f"  +{v:.0f}% {k}",
                bg=COR_PAINEL, fg=COR_VERDE, font=FONTE_PEQUENA).pack(anchor="w")

    def _deletar(self, lid):
        if messagebox.askyesno("Confirmar","Deletar esta linhagem?"):
            lin_mod.deletar_linhagem(lid)
            for w in self._det.winfo_children():
                w.destroy()
            tk.Label(self._det, text="Selecione uma\nlinhagem",
                bg=COR_PAINEL, fg=COR_TEXTO_DIM,
                font=FONTE_PEQUENA).pack(expand=True)
            self._atualizar_lista()


class AppRevo(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Projeto REVO RPG — AR Softworks™")
        self.configure(bg=COR_FUNDO)
        self.resizable(True, True)
        self._tela_atual = None
        self._jogador    = None
        self._inimigo    = None

        rod = tk.Frame(self, bg="#0a0a1a")
        rod.pack(side="bottom", fill="x")
        tk.Label(rod,
            text="Projeto REVO RPG  ·  AR Softworks™  ·  v0.1.0-alpha",
            bg="#0a0a1a", fg="#333355",
            font=("Courier New", 8)).pack(pady=3)

        self.mostrar_menu()

    def _trocar(self, tela, w, h):
        if self._tela_atual:
            self._tela_atual.destroy()
        tela.pack(fill="both", expand=True)
        self._tela_atual = tela
        self._centralizar(w, h)

    def mostrar_menu(self):
        self._trocar(TelaMenu(self), 420, 480)

    def mostrar_construtor(self):
        self._trocar(TelaConstrutor(self), 920, 680)

    def mostrar_inventario(self, ao_confirmar=None):
        self._trocar(TelaInventario(self, ao_confirmar), 1280, 720)

    def mostrar_construtor_linhagem(self, pid_editar=None):
        self._trocar(TelaConstruторLinhagem(self, pid_editar), 1000, 700)

    def mostrar_inventario_linhagem(self):
        self._trocar(TelaInventarioLinhagem(self), 1280, 720)

    def mostrar_construtor_lin(self, lid_editar=None):
        self._trocar(TelaConstrutorLinhagem(self, lid_editar), 1100, 720)

    def mostrar_inventario_lin(self):
        self._trocar(TelaInventarioLinhas(self), 1280, 720)

    def iniciar_jogo(self):
        self._trocar(
            TelaCriacao(self,
                ao_confirmar=self._ao_criar_jogador,
                titulo="CRIAÇÃO DE PERSONAGEM",
                subtitulo="Preencha os dados do seu personagem"),
            500, 680)

    def _ao_criar_jogador(self, dados, carisma_total):
        self._jogador = self._montar(dados, carisma_total)
        self._trocar(
            TelaCriacao(self,
                ao_confirmar=self._ao_criar_inimigo,
                titulo="CRIAÇÃO DO INIMIGO",
                subtitulo="Preencha os dados do seu oponente"),
            500, 680)

    def _ao_criar_inimigo(self, dados, carisma_total):
        self._inimigo = self._montar(dados, carisma_total)
        self.mostrar_inventario(ao_confirmar=self._ir_batalha)

    def _ir_batalha(self):
        self._trocar(
            TelaBatalha(self, self._jogador, self._inimigo),
            1280, 800)
        self.state("zoomed")

    def _montar(self, dados, carisma_total):
        m = criar_memoria()
        m["nome"]   = dados["nome"]
        m["peso"]   = dados["peso"]
        m["altura"] = dados["altura"]
        m["imc"]    = calcular_imc(m)
        cf = carisma_total
        m["atributos"]["Carisma"]["regra"] = lambda mem: cf
        atualizar_atributos(m)
        calcular_recursos(m)
        calcular_combate(m)
        return m

    def _centralizar(self, largura, altura):
        self.update_idletasks()
        x = (self.winfo_screenwidth()  - largura) // 2
        y = (self.winfo_screenheight() - altura)  // 2
        self.geometry(f"{largura}x{altura}+{x}+{y}")


if __name__ == "__main__":
    app = AppRevo()
    app.mainloop()
