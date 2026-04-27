class SemanticError(Exception):
    pass

class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = {}

    def visit(self, node):
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        raise SemanticError(f"Nu exista metoda de vizitare pentru nodul: {type(node).__name__}")

    def visit_Program(self, node):
        for stmt in node.statements:
            self.visit(stmt)

    def visit_Assignment(self, node):
        self.visit(node.expr)

        self.symbol_table[node.var_name] = True

        print(f"[Semantic] Variabila '{node.var_name}' a fost inregistrata.")

    def visit_BinOp(self, node):
        self.visit(node.left)
        self.visit(node.right)
        
        if node.op == '/' or node.op == '%':
            if type(node.right).__name__ == 'Num' and node.right.value == 0:
                raise SemanticError("Eroare Semantica: Impartire la zero detectata")

    def visit_Num(self, node):
        pass

    def visit_Var(self, node):
        if node.name not in self.symbol_table:
            raise SemanticError(f"Eroare Semantica: Variabila '{node.name}' este utilizata, dar nu a fost declarata!")

    def visit_IfStmt(self, node):
        self.visit(node.condition)

        for stmt in node.body:
            self.visit(stmt)

    def visit_PrintStmt(self, node):
        self.visit(node.expr)


if __name__ == '__main__':
    
    from parser import Program, Assignment, BinOp, Num, Var, PrintStmt
    
    ast = Program([
        Assignment('x', Num(10)),
        Assignment('y', BinOp(BinOp(Var('x'), '*', Num(2)), '+', Num(5))),
        PrintStmt(Var('y')),
    ])
    
    analyzer = SemanticAnalyzer()
    
    print("Analiza semantica")
    
    try:
        analyzer.visit(ast)
        print("Analiza semantica s-a incheiat cu succes! Nicio eroare gasita.")
    
    except SemanticError as e:
        print(f"COMPILAREA A ESUAT: {e}")