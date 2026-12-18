#!/usr/bin/env python3
"""
Gerador de Senhas v2
- Usa o módulo `secrets` (criptograficamente seguro), não `random`.
- Modos: aleatória, frase-senha, pronunciável, PIN, token hexadecimal.
- Sem argumentos abre a interface gráfica; com argumentos funciona via terminal.

Exemplos CLI:
  python gerador_senhas.py --modo aleatoria -t 20 -q 5
  python gerador_senhas.py --modo frase -p 5 --sep -
  python gerador_senhas.py --modo pin -t 8
Para gerar o .exe:
  pip install pyinstaller
  pyinstaller --onefile --windowed --name GeradorSenhas gerador_senhas.py
"""
import argparse
import math
import secrets
import string
import sys

SIMBOLOS_PADRAO = "!@#$%&*?+-_=.,;:"
AMBIGUOS = set("Il1O0o|`'\"")
VOGAIS = "aeiou"
CONSOANTES = "bcdfghjklmnprstvz"

PALAVRAS = sorted(set("""
abacate abelha aldeia almofada amora andorinha anel areia arroz aurora azeitona
balsa banana barco bateria biscoito bolso borboleta brisa bruxa cabana cacto
cadeira cafe caixa camelo caneca canoa capim carvao castelo cavalo cebola cereja
chave chuva cidade cinza coelho colmeia coral coruja crista cubo dado delta
diamante dragao duna elefante embrulho engrenagem escada espelho estrela falcao
farol feijao ferro figueira flauta floresta fogueira folha formiga fruta gaita
galho gelo girassol golfinho grama grilo guitarra harpa horizonte ilha imã
janela jardim jaguar joaninha jornal lago lanterna laranja leao lenha limao
livro lobo lua macaco madeira mala mamao manga mapa marmore martelo melao
montanha morango muralha navio neblina ninho nuvem oceano onibus orquidea ostra
ouro panela papel pedra penas pera pinguim piano planeta pomar ponte porto
prato pulga queijo quintal raio relogio rio roda rosa sabia sapato selva
semente serpente sino sol sombra sorvete tartaruga tempestade tigre tijolo
tomate torre trem trigo tucano tulipa ursa vagalume valente vela veludo verao
vento violao vulcao xadrez zebra zimbro
""".split()))


# ---------------------------------------------------------------- geradores
def _baralhar(lista):
    secrets.SystemRandom().shuffle(lista)
    return lista


def gerar_aleatoria(tam=16, maius=True, minus=True, nums=True, simb=True,
                    sem_ambiguos=False, simbolos=SIMBOLOS_PADRAO):
    bases = []
    if minus:
        bases.append(string.ascii_lowercase)
    if maius:
        bases.append(string.ascii_uppercase)
    if nums:
        bases.append(string.digits)
    if simb and simbolos:
        bases.append(simbolos)
    grupos = []
    for g in bases:
        if sem_ambiguos:
            g = "".join(c for c in g if c not in AMBIGUOS)
        if g:
            grupos.append(g)
    if not grupos:
        raise ValueError("Selecione ao menos um tipo de caractere.")
    if tam < len(grupos):
        raise ValueError(f"Tamanho mínimo para essas opções: {len(grupos)}.")
    pool = "".join(grupos)
    # garante ao menos 1 caractere de cada grupo escolhido
    senha = [secrets.choice(g) for g in grupos]
    senha += [secrets.choice(pool) for _ in range(tam - len(grupos))]
    return "".join(_baralhar(senha)), tam * math.log2(len(pool))


def gerar_frase(palavras=5, sep="-", capitalizar=True, com_numero=True):
    if palavras < 2:
        raise ValueError("Use ao menos 2 palavras.")
    escolhidas = [secrets.choice(PALAVRAS) for _ in range(palavras)]
    if capitalizar:
        escolhidas = [p.capitalize() for p in escolhidas]
    bits = palavras * math.log2(len(PALAVRAS))
    if com_numero:
        escolhidas[secrets.randbelow(palavras)] += str(secrets.randbelow(100))
        bits += math.log2(100 * palavras)
    return sep.join(escolhidas), bits


def gerar_pronunciavel(tam=12, com_numero=True, com_simbolo=True):
    if tam < 6:
        raise ValueError("Tamanho mínimo: 6.")
    extras = int(com_numero) + int(com_simbolo)
    n_letras = tam - extras
    letras, bits = [], 0.0
    for i in range(n_letras):
        base = CONSOANTES if i % 2 == 0 else VOGAIS
        c = secrets.choice(base)
        letras.append(c.upper() if secrets.randbelow(4) == 0 else c)
        bits += math.log2(len(base)) + 0.8  # +~0.8 bit pela caixa aleatória
    sufixo = ""
    if com_numero:
        sufixo += secrets.choice(string.digits)
        bits += math.log2(10)
    if com_simbolo:
        sufixo += secrets.choice(SIMBOLOS_PADRAO)
        bits += math.log2(len(SIMBOLOS_PADRAO))
    return "".join(letras) + sufixo, bits


def gerar_pin(tam=6):
    if tam < 4:
        raise ValueError("PIN mínimo: 4 dígitos.")
    return "".join(secrets.choice(string.digits) for _ in range(tam)), tam * math.log2(10)


def gerar_token_hex(tam=32):
    if tam < 8:
        raise ValueError("Token mínimo: 8 caracteres.")
    return secrets.token_hex((tam + 1) // 2)[:tam], tam * 4.0


def classificar(bits):
    if bits < 40:
        return "Muito fraca"
    if bits < 60:
        return "Fraca"
    if bits < 80:
        return "Boa"
    if bits < 100:
        return "Forte"
    return "Excelente"


# ---------------------------------------------------------------------- CLI
def rodar_cli(args):
    try:
        for _ in range(args.q):
            if args.modo == "aleatoria":
                s, b = gerar_aleatoria(args.t, not args.sem_maius, not args.sem_minus,
                                       not args.sem_nums, not args.sem_simb,
                                       args.sem_ambiguos, args.simbolos)
            elif args.modo == "frase":
                s, b = gerar_frase(args.p, args.sep, True, not args.sem_nums)
            elif args.modo == "pronunciavel":
                s, b = gerar_pronunciavel(args.t)
            elif args.modo == "pin":
                s, b = gerar_pin(args.t)
            else:
                s, b = gerar_token_hex(args.t)
            print(f"{s}    [{b:.0f} bits - {classificar(b)}]")
    except ValueError as e:
        print("Erro:", e, file=sys.stderr)
        sys.exit(1)


# ---------------------------------------------------------------------- GUI
def rodar_gui():
    import tkinter as tk
    from tkinter import ttk, messagebox

    root = tk.Tk()
    root.title("Gerador de Senhas v2")
    root.resizable(False, False)
    pad = {"padx": 8, "pady": 4}

    modos = {
        "Aleatória": "aleatoria",
        "Frase-senha": "frase",
        "Pronunciável": "pronunciavel",
        "PIN numérico": "pin",
        "Token hexadecimal": "token",
    }
    v_modo = tk.StringVar(value="Aleatória")
    v_tam = tk.IntVar(value=16)
    v_pal = tk.IntVar(value=7)
    v_qtd = tk.IntVar(value=5)
    v_sep = tk.StringVar(value="-")
    v_simbs = tk.StringVar(value=SIMBOLOS_PADRAO)
    v_maius, v_minus, v_nums, v_simb, v_amb = (tk.BooleanVar(value=True) for _ in range(5))
    v_amb.set(False)
    v_info = tk.StringVar(value="")

    f = ttk.Frame(root, padding=10)
    f.grid()

    ttk.Label(f, text="Modo:").grid(row=0, column=0, sticky="w", **pad)
    ttk.Combobox(f, textvariable=v_modo, values=list(modos), state="readonly",
                 width=22).grid(row=0, column=1, columnspan=2, sticky="w", **pad)

    ttk.Label(f, text="Tamanho:").grid(row=1, column=0, sticky="w", **pad)
    ttk.Spinbox(f, from_=4, to=128, textvariable=v_tam, width=6).grid(row=1, column=1, sticky="w", **pad)
    ttk.Label(f, text="Nº de palavras:").grid(row=1, column=2, sticky="e", **pad)
    ttk.Spinbox(f, from_=2, to=12, textvariable=v_pal, width=6).grid(row=1, column=3, sticky="w", **pad)

    ttk.Label(f, text="Quantidade:").grid(row=2, column=0, sticky="w", **pad)
    ttk.Spinbox(f, from_=1, to=50, textvariable=v_qtd, width=6).grid(row=2, column=1, sticky="w", **pad)
    ttk.Label(f, text="Separador:").grid(row=2, column=2, sticky="e", **pad)
    ttk.Entry(f, textvariable=v_sep, width=6).grid(row=2, column=3, sticky="w", **pad)

    opc = ttk.LabelFrame(f, text="Caracteres (modo aleatória / números na frase)")
    opc.grid(row=3, column=0, columnspan=4, sticky="we", **pad)
    ttk.Checkbutton(opc, text="Maiúsculas", variable=v_maius).grid(row=0, column=0, sticky="w", **pad)
    ttk.Checkbutton(opc, text="Minúsculas", variable=v_minus).grid(row=0, column=1, sticky="w", **pad)
    ttk.Checkbutton(opc, text="Números", variable=v_nums).grid(row=0, column=2, sticky="w", **pad)
    ttk.Checkbutton(opc, text="Símbolos", variable=v_simb).grid(row=1, column=0, sticky="w", **pad)
    ttk.Checkbutton(opc, text="Evitar ambíguos (Il1O0o)", variable=v_amb).grid(
        row=1, column=1, columnspan=2, sticky="w", **pad)
    ttk.Label(opc, text="Símbolos permitidos:").grid(row=2, column=0, sticky="w", **pad)
    ttk.Entry(opc, textvariable=v_simbs, width=32).grid(row=2, column=1, columnspan=3, sticky="w", **pad)

    saida = tk.Text(f, width=58, height=11, font=("Consolas", 11), wrap="none")
    saida.grid(row=4, column=0, columnspan=4, **pad)
    ttk.Label(f, textvariable=v_info).grid(row=5, column=0, columnspan=4, sticky="w", **pad)

    def gerar():
        modo = modos[v_modo.get()]
        linhas, melhor = [], None
        try:
            for _ in range(v_qtd.get()):
                if modo == "aleatoria":
                    s, b = gerar_aleatoria(v_tam.get(), v_maius.get(), v_minus.get(), v_nums.get(),
                                           v_simb.get(), v_amb.get(), v_simbs.get())
                elif modo == "frase":
                    s, b = gerar_frase(v_pal.get(), v_sep.get(), True, v_nums.get())
                elif modo == "pronunciavel":
                    s, b = gerar_pronunciavel(v_tam.get(), v_nums.get(), v_simb.get())
                elif modo == "pin":
                    s, b = gerar_pin(v_tam.get())
                else:
                    s, b = gerar_token_hex(v_tam.get())
                linhas.append(s)
                melhor = b
        except (ValueError, tk.TclError) as e:
            messagebox.showerror("Erro", str(e))
            return
        saida.delete("1.0", "end")
        saida.insert("1.0", "\n".join(linhas))
        v_info.set(f"Entropia: ~{melhor:.0f} bits — {classificar(melhor)}")

    def copiar():
        txt = saida.get("1.0", "end").strip()
        if txt:
            root.clipboard_clear()
            root.clipboard_append(txt)
            v_info.set("Copiado para a área de transferência.")
            # limpa o clipboard após 30s por segurança
            root.after(30000, lambda: root.clipboard_clear())

    bt = ttk.Frame(f)
    bt.grid(row=6, column=0, columnspan=4, pady=6)
    ttk.Button(bt, text="Gerar", command=gerar).grid(row=0, column=0, padx=6)
    ttk.Button(bt, text="Copiar tudo", command=copiar).grid(row=0, column=1, padx=6)
    gerar()
    root.mainloop()


def main():
    if len(sys.argv) == 1:
        rodar_gui()
        return
    ap = argparse.ArgumentParser(description="Gerador de senhas seguro")
    ap.add_argument("--modo", choices=["aleatoria", "frase", "pronunciavel", "pin", "token"],
                    default="aleatoria")
    ap.add_argument("-t", type=int, default=16, help="tamanho")
    ap.add_argument("-p", type=int, default=7, help="nº de palavras (frase)")
    ap.add_argument("-q", type=int, default=1, help="quantidade")
    ap.add_argument("--sep", default="-")
    ap.add_argument("--simbolos", default=SIMBOLOS_PADRAO)
    ap.add_argument("--sem-maius", action="store_true")
    ap.add_argument("--sem-minus", action="store_true")
    ap.add_argument("--sem-nums", action="store_true")
    ap.add_argument("--sem-simb", action="store_true")
    ap.add_argument("--sem-ambiguos", action="store_true")
    rodar_cli(ap.parse_args())


if __name__ == "__main__":
    main()