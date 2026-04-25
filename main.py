from Scanner import lexer, ler_arquivo
from parser import Parser

codigo = ler_arquivo('exemplo.pass.txt')

tokens = lexer(codigo)

parser = Parser(tokens)
parser.program()

print("Código válido!")


print("\nCódigo intermediário:")
for line in parser.code:
    print(line)