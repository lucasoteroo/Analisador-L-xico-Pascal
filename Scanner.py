import re

PALAVRAS_RESERVADAS = set([
    'program', 'var', 'integer', 'real',
    'procedure', 'begin', 'end',
    'if', 'then', 'else', 'while', 'do'
])

TOKEN_SCANNER = [
    ('NUMBER',   r'\d+(\.\d+)?'),            #NUMEROS INTEIROS OU NÃO
    ('ASSIGN',   r':='),                     #ATRIBUIÇÃO DE VALOR
    ('OP',       r'[+\-*/]'),                #OPERADORES
    ('ID', r'[a-zA-Z][a-zA-Z0-9]*'),         #PALAVRAS RESERVADAS
    ('RELOP',    r'(<=|>=|<>|=|<|>)'),       #COMPARAÇÕES
    ('LPAREN',   r'\('),                     #PARENTÊSE QUE ABRE(
    ('RPAREN',   r'\)'),                     #PARENTÊSE QUE FECHA (
    ('SEMI',     r';'),                      #FIM DE COMANDO
    ('COMMA',    r','),                      #SEPARADOR
    ('DOT',      r'\.'),                     #FINAL DO PROGRAMA
    ('SKIP',     r'[ \t\n]+'),               #ESPAÇOS, TAB E QUEBRA DE LINHA
    ('COLON', r':'),                         #DECLARAÇÃO DE TIPO
    ('MISMATCH', r'.')                       #QUALQUER COISA INVÁLIDA
]

def lexer(code):
    tokens = []
    regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_SCANNER)

    for match in re.finditer(regex, code):
        kind = match.lastgroup
        value = match.group()

        if kind == 'SKIP':
            continue

        elif kind == 'MISMATCH':
            raise RuntimeError(f'Erro léxico: {value}')

        elif kind == 'ID':
            if value.lower() in PALAVRAS_RESERVADAS:
                tokens.append((value.upper(), value))
            else:
                tokens.append(('ID', value))

        else:
            tokens.append((kind, value))

    return tokens  


def ler_arquivo(caminho):
    with open(caminho, 'r', encoding='utf-8') as f:
        return f.read()


codigo = ler_arquivo('exemplo.pass.txt')
tokens = lexer(codigo)

for t in tokens:
    print(t)