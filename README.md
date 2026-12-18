# 🔐 Gerador de Senhas

Gerador de senhas em Python com interface gráfica e modo terminal. Usa o módulo `secrets` da biblioteca padrão, que é criptograficamente seguro, em vez do `random`.

Não precisa instalar nenhuma dependência para rodar o script. Só o Python 3 com `tkinter`, que já vem no instalador oficial do Windows.

## Recursos

- **5 modos de geração**
  - **Aleatória:** escolha maiúsculas, minúsculas, números e símbolos. Garante pelo menos um caractere de cada tipo marcado.
  - **Frase-senha:** palavras em português com separador e número opcional, por exemplo `Caneca38-Castelo-Diamante-Planeta-Carvao-Lua-Aldeia`.
  - **Pronunciável:** alterna consoantes e vogais, por exemplo `toGezatObo8+`. Fácil de ditar.
  - **PIN numérico:** só dígitos.
  - **Token hexadecimal:** útil para chaves e tokens de API.
- **Opção para evitar caracteres ambíguos** (`I l 1 O 0 o`), útil para senhas digitadas à mão.
- **Conjunto de símbolos personalizável.**
- **Cálculo de entropia** em bits, com classificação de "Muito fraca" a "Excelente".
- **Geração em lote:** até 50 senhas de uma vez.
- **Botão "Copiar tudo"**, que limpa a área de transferência automaticamente após 30 segundos.

## Como usar

### Interface gráfica

Execute sem argumentos:

```bash
python gerador_senhas.py
```

### Linha de comando

```bash
# 5 senhas aleatórias de 20 caracteres, sem caracteres ambíguos
python gerador_senhas.py --modo aleatoria -t 20 -q 5 --sem-ambiguos

# Frase-senha com 7 palavras separadas por "-"
python gerador_senhas.py --modo frase -p 7 --sep -

# Senha pronunciável de 12 caracteres
python gerador_senhas.py --modo pronunciavel -t 12

# PIN de 8 dígitos
python gerador_senhas.py --modo pin -t 8

# Token hexadecimal de 32 caracteres
python gerador_senhas.py --modo token -t 32
```

### Opções

| Opção | Descrição | Padrão |
|---|---|---|
| `--modo` | `aleatoria`, `frase`, `pronunciavel`, `pin` ou `token` | `aleatoria` |
| `-t` | Tamanho da senha | `16` |
| `-p` | Número de palavras (modo `frase`) | `7` |
| `-q` | Quantidade de senhas a gerar | `1` |
| `--sep` | Separador entre palavras (modo `frase`) | `-` |
| `--simbolos` | Símbolos permitidos | `!@#$%&*?+-_=.,;:` |
| `--sem-maius` | Remove letras maiúsculas | — |
| `--sem-minus` | Remove letras minúsculas | — |
| `--sem-nums` | Remove números | — |
| `--sem-simb` | Remove símbolos | — |
| `--sem-ambiguos` | Evita caracteres parecidos (`Il1O0o`) | — |

## Gerando o executável (.exe)

```powershell
python -m pip install pyinstaller
python -m PyInstaller --onefile --windowed --name GeradorSenhas .\gerador_senhas.py
```

O executável é criado em `dist\GeradorSenhas.exe`.

**Observações:**

- Use `python -m PyInstaller` (com `P` e `I` maiúsculos) para não depender do PATH do Windows.
- O `--windowed` esconde o console. Para usar o modo terminal no `.exe`, remova essa flag.
- Executáveis gerados com `--onefile` podem causar falso positivo em antivírus. Se acontecer, adicione uma exceção para a pasta `dist` ou gere sem `--onefile`.

## Sobre a força das senhas

A entropia exibida é uma estimativa em bits. Como referência:

| Bits | Classificação |
|---|---|
| menos de 40 | Muito fraca |
| 40 a 59 | Fraca |
| 60 a 79 | Boa |
| 80 a 99 | Forte |
| 100 ou mais | Excelente |

A lista embutida de palavras tem 164 termos (cerca de 7,4 bits por palavra). Por isso o padrão do modo frase-senha é 7 palavras. Para frases mais fortes com menos palavras, aumente a lista `PALAVRAS` no código.

## Segurança

- As senhas são geradas localmente e nada é enviado para a internet nem salvo em disco.
- Use um gerenciador de senhas para guardar o que for gerado.
- Não reutilize a mesma senha em serviços diferentes.

## Autor

João Vitor Torresan Encarnação — [@joaotorresanTI](https://github.com/joaotorresanTI)
