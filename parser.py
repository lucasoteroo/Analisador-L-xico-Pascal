class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

        # Escopo
        self.scopes = [{}]
        self.procedures = set()

        # Código intermediário
        self.code = []
        self.temp_count = 0

        self.label_count = 0
    
    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    # =============================
    # UTIL
    # =============================
    def current_token(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return ('EOF', '')

    def match(self, expected_type):
        token = self.current_token()

        if token[0] == expected_type:
            self.pos += 1
        else:
            raise Exception(f"Erro sintático: esperado {expected_type}, encontrado {token}")

    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    # =============================
    # ESCOPO
    # =============================
    def enter_scope(self):
        self.scopes.append({})

    def exit_scope(self):
        self.scopes.pop()

    def declare(self, name, tipo):
        if name in self.scopes[-1]:
            raise Exception(f"Erro: variável '{name}' já declarada neste escopo")
        self.scopes[-1][name] = tipo

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

    # =============================
    # GRAMÁTICA
    # =============================
    def program(self):
        self.match('PROGRAM')
        self.match('ID')
        self.match('SEMI')
        self.declarations()
        self.block()
        self.match('DOT')

    def declarations(self):
        if self.current_token()[0] == 'VAR':
            self.variable_declarations()

        while self.current_token()[0] == 'PROCEDURE':
            self.procedure_declaration()

    def variable_declarations(self):
        self.match('VAR')

        while self.current_token()[0] == 'ID':
            ids = self.identifier_list_collect()
            self.match('COLON')

            if self.current_token()[0] in ('INTEGER', 'REAL'):
                tipo = self.current_token()[0]
                self.match(tipo)
            else:
                raise Exception("Erro: tipo esperado")

            for var in ids:
                self.declare(var, tipo)

            self.match('SEMI')

    def identifier_list_collect(self):
        ids = []

        ids.append(self.current_token()[1])
        self.match('ID')

        while self.current_token()[0] == 'COMMA':
            self.match('COMMA')
            ids.append(self.current_token()[1])
            self.match('ID')

        return ids

    def procedure_declaration(self):
        self.match('PROCEDURE')

        name = self.current_token()[1]

        if name in self.procedures:
            raise Exception(f"Erro: procedure '{name}' já declarada")

        self.procedures.add(name)

        self.match('ID')
        self.match('SEMI')

        self.enter_scope()  # escopo local

        self.declarations()
        self.block()

        self.exit_scope()

        self.match('SEMI')

    def block(self):
        self.match('BEGIN')
        self.statements()
        self.match('END')

    def statements(self):
        self.statement()

        while self.current_token()[0] == 'SEMI':
            self.match('SEMI')
            self.statement()

    # =============================
    # STATEMENT
    # =============================
    def statement(self):
        token = self.current_token()

        if token[0] == 'ID':
            name = token[1]
            self.match('ID')

            if self.current_token()[0] == 'ASSIGN':
                var_tipo = self.lookup(name)

                if var_tipo is None:
                    raise Exception(f"Erro: variável '{name}' não declarada")

                self.match('ASSIGN')
                result, expr_tipo = self.expression()

                # verificação de tipo
                if var_tipo != expr_tipo:
                    raise Exception(f"Erro de tipo: {name} é {var_tipo} mas recebeu {expr_tipo}")

                self.code.append(f"{name} = {result}")

            elif self.current_token()[0] == 'LPAREN':
                if name not in self.procedures:
                    raise Exception(f"Erro: procedure '{name}' não declarada")

                self.match('LPAREN')
                self.match('RPAREN')

                self.code.append(f"call {name}")

            else:
                raise Exception(f"Uso inválido de identificador '{name}'")

        elif token[0] == 'BEGIN':
            self.block()

        elif token[0] == 'IF':
            self.match('IF')
            cond, _ = self.expression()

            label_else = self.new_label()
            label_end = self.new_label()

            self.code.append(f"ifFalse {cond} goto {label_else}")

            self.match('THEN')
            self.statement()

            self.code.append(f"goto {label_end}")
            self.code.append(f"{label_else}:")

            if self.current_token()[0] == 'ELSE':
                self.match('ELSE')
                self.statement()

            self.code.append(f"{label_end}:")

        elif token[0] == 'WHILE':
            self.match('WHILE')

            label_start = self.new_label()
            label_end = self.new_label()

            self.code.append(f"{label_start}:")

            cond, _ = self.expression()

            self.code.append(f"ifFalse {cond} goto {label_end}")

            self.match('DO')
            self.statement()

            self.code.append(f"goto {label_start}")
            self.code.append(f"{label_end}:")

        else:
            pass

    # =============================
    # EXPRESSÕES (com tipo + código)
    # =============================
    def expression(self):
        left, tipo1 = self.simple_expression()

        if self.current_token()[0] == 'RELOP':
            op = self.current_token()[1]
            self.match('RELOP')

            right, tipo2 = self.simple_expression()

            temp = self.new_temp()
            self.code.append(f"{temp} = {left} {op} {right}")

            return temp, 'BOOLEAN'

        return left, tipo1

    def simple_expression(self):
        left, tipo = self.term()

        while self.current_token()[1] in ('+', '-'):
            op = self.current_token()[1]
            self.match('OP')

            right, tipo2 = self.term()

            # promoção de tipo
            if tipo != tipo2:
                tipo = 'REAL'

            temp = self.new_temp()
            self.code.append(f"{temp} = {left} {op} {right}")

            left = temp

        return left, tipo

    def term(self):
        left, tipo = self.factor()

        while self.current_token()[1] in ('*', '/'):
            op = self.current_token()[1]
            self.match('OP')

            right, tipo2 = self.factor()

            if tipo != tipo2:
                tipo = 'REAL'

            temp = self.new_temp()
            self.code.append(f"{temp} = {left} {op} {right}")

            left = temp

        return left, tipo

    def factor(self):
        token = self.current_token()

        if token[0] == 'ID':
            name = token[1]
            tipo = self.lookup(name)

            if tipo is None:
                raise Exception(f"Erro: variável '{name}' não declarada")

            self.match('ID')
            return name, tipo

        elif token[0] == 'NUMBER':
            value = token[1]
            self.match('NUMBER')

            if '.' in value:
                return value, 'REAL'
            return value, 'INTEGER'

        elif token[0] == 'LPAREN':
            self.match('LPAREN')
            result, tipo = self.expression()
            self.match('RPAREN')
            return result, tipo

        else:
            raise Exception(f"Erro em factor: {token}")