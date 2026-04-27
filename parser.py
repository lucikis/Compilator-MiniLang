from lexer import Lexer

class ASTNode:
    pass


class Program(ASTNode):
    def __init__(self, statements):
        self.statements = statements
    def __repr__(self): return f"Program({self.statements})"


class Assignment(ASTNode):
    def __init__(self, var_name, expr):
        self.var_name = var_name
        self.expr = expr
    def __repr__(self): return f"Assign({self.var_name} = {self.expr})"

class BinOp(ASTNode):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right
    def __repr__(self): return f"BinOp({self.left} {self.op} {self.right})"

class Num(ASTNode):
    def __init__(self, value):
        self.value = value
    def __repr__(self): return f"Num({self.value})"

class Var(ASTNode):
    def __init__(self, name):
        self.name = name
    def __repr__(self): return f"Var({self.name})"

class IfStmt(ASTNode):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body
    def __repr__(self): return f"If({self.condition}) -> {self.body}"

class PrintStmt(ASTNode):
    def __init__(self, expr):
        self.expr = expr
    def __repr__(self): return f"Print({self.expr})"


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[self.pos] if self.tokens else None

    def advance(self):
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]
        else:
            self.current_token = None

    def eat(self, expected_type):
        if self.current_token and self.current_token.type == expected_type:
            self.advance()
        else:
            actual_type = self.current_token.type if self.current_token else "EOF"
            raise SyntaxError(f"Eroare de sintaxa: ma asteptam la {expected_type}, am primit {actual_type}")

    def parse_program(self):
        statements = []
        while self.current_token is not None:
            statements.append(self.parse_statement())
        return Program(statements)

    def parse_statement(self):
        if self.current_token.type == 'KEYWORD':
            if self.current_token.value == 'if':
                return self.parse_if()
            elif self.current_token.value == 'print':
                return self.parse_print()
        elif self.current_token.type == 'ID':
            return self.parse_assignment()
        
        raise SyntaxError(f"Instructiune necunoscuta: {self.current_token.value}")

    def parse_assignment(self):
        var_name = self.current_token.value
        self.eat('ID')
        self.eat('ASSIGN')
        expr = self.parse_expression()
        self.eat('SEMI')
        return Assignment(var_name, expr)

    def parse_if(self):
        self.eat('KEYWORD')
        self.eat('LPAREN')
        condition = self.parse_expression()
        self.eat('RPAREN')
        self.eat('LBRACE')
        
        body = []
        while self.current_token and self.current_token.type != 'RBRACE':
            body.append(self.parse_statement())
            
        self.eat('RBRACE')
        return IfStmt(condition, body)

    def parse_print(self):
        self.eat('KEYWORD')
        self.eat('LPAREN')
        expr = self.parse_expression()
        self.eat('RPAREN')
        self.eat('SEMI')
        return PrintStmt(expr)

    def parse_expression(self):
        node = self.parse_term()
        
        while self.current_token and self.current_token.type in ('ARITH', 'COMPARE'):
            op = self.current_token.value
            self.eat(self.current_token.type)
            right = self.parse_term()
            node = BinOp(node, op, right)
            
        return node

    def parse_term(self):
        token = self.current_token
        if token.type == 'INT':
            self.eat('INT')
            return Num(int(token.value))
        elif token.type == 'ID':
            self.eat('ID')
            return Var(token.value)
        else:
            raise SyntaxError(f"Eroare de sintaxa in expresie la tokenul: {token}")


if __name__ == '__main__':
    
    source_code = """
    x=10;
    y = x *2 + 5;
    if (y > 20) {
        print(y);
    }
    """
    
    lexer = Lexer(source_code)
    tokens = lexer.tokenize()
    
    parser = Parser(tokens)
    ast = parser.parse_program()
    
    print("Arborele de Sintaxa Abstract (AST):")
    for stmt in ast.statements:
        print(stmt)