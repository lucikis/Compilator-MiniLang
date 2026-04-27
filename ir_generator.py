class IRGenerator:
    def __init__(self):
        self.instructions = []
        
        self.temp_count = 0
        
        self.label_count = 0

    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def generate(self, node):
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        raise Exception(f"Nu exista metoda de generare IR pentru nodul: {type(node).__name__}")

    def visit_Program(self, node):
        for stmt in node.statements:
            self.generate(stmt)
        return self.instructions

    def visit_Num(self, node):
        return node.value

    def visit_Var(self, node):
        return node.name

    def visit_BinOp(self, node):
        left = self.generate(node.left)
        right = self.generate(node.right)

        if isinstance(left, (int, float)) and isinstance(right, (int, float)):
            if node.op == '+': return left + right
            if node.op == '-': return left - right
            if node.op == '*': return left * right
            if node.op == '/': 
                return left / right if right != 0 else 0
            if node.op == '>': return left > right
            if node.op == '<': return left < right

        temp_var = self.new_temp()
        self.instructions.append(f"{temp_var} = {left} {node.op} {right}")
        return temp_var

    def visit_Assignment(self, node):
        expr_result = self.generate(node.expr)
        self.instructions.append(f"{node.var_name} = {expr_result}")

    def visit_PrintStmt(self, node):
        expr_result = self.generate(node.expr)
        self.instructions.append(f"print {expr_result}")

    def visit_IfStmt(self, node):
        cond_result = self.generate(node.condition)
        
        label_end = self.new_label()
        
        self.instructions.append(f"ifFalse {cond_result} goto {label_end}")
        
        for stmt in node.body:
            self.generate(stmt)
            
        self.instructions.append(f"{label_end}:")


if __name__ == '__main__':
    
    from parser import Program, Assignment, BinOp, Num, Var, IfStmt, PrintStmt
    
    ast = Program([
        Assignment('x', Num(10)),
        Assignment('y', BinOp(BinOp(Var('x'), '*', Num(2)), '+', Num(5))),
        
        Assignment('z', BinOp(Num(2), '+', BinOp(Num(3), '*', Num(4)))),
        
        IfStmt(
            BinOp(Var('y'), '>', Num(20)),
            [PrintStmt(Var('y'))]
        )
    ])

    generator = IRGenerator()
    ir_code = generator.generate(ast)

    print("Cod intermediar:")
    for instr in ir_code:
        print(instr)