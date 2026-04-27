import re

class ASMGenerator:
    def __init__(self, ir_code):
        self.ir_code = ir_code
        self.data_section = [
            "section .data",
            '    fmt db "%d", 10, 0  ; Format pentru afisarea numerelor intregi urmate de newline'
        ]
        self.bss_section = [
            "section .bss"
        ]
        self.text_section = [
            "section .text",
            "    global main",
            "    extern printf",
            "",
            "main:",
            "    push rbp",          
            "    mov rbp, rsp"
        ]
        self.variables = set()

    def generate(self):
        for instr in self.ir_code:
            instr = instr.strip()
            if not instr:
                continue

            if instr.endswith(":"):
                self.text_section.append(f"{instr}")
                continue

            if instr.startswith("print "):
                var_name = instr.split(" ")[1]
                self.text_section.extend([
                    f"    ; --- print {var_name} ---",
                    f"    mov rdi, fmt",             
                    f"    mov esi, dword [{var_name}]",
                    f"    xor eax, eax",             
                    f"    call printf"               
                ])
                continue

            if instr.startswith("ifFalse "):
                parts = instr.split(" ")
                cond_var = parts[1]
                label = parts[3]
                self.text_section.extend([
                    f"    ; --- {instr} ---",
                    f"    cmp dword [{cond_var}], 0", 
                    f"    je {label}"                 
                ])
                continue

            if "=" in instr:
                left, right = instr.split("=", 1)
                left = left.strip()
                right = right.strip()
                
                if left not in self.variables:
                    self.variables.add(left)
                    self.bss_section.append(f"    {left} resd 1") 

                parts = right.split()
                if len(parts) == 1:
                    val = parts[0]
                    self.text_section.append(f"    ; --- {left} = {val} ---")
                    if val.isdigit(): 
                        self.text_section.append(f"    mov dword [{left}], {val}")
                    else:             
                        self.text_section.append(f"    mov eax, dword [{val}]")
                        self.text_section.append(f"    mov dword [{left}], eax")
                
                elif len(parts) == 3:
                    op1, operator, op2 = parts
                    self.text_section.append(f"    ; --- {left} = {op1} {operator} {op2} ---")
                    
                    if op1.isdigit():
                        self.text_section.append(f"    mov eax, {op1}")
                    else:
                        self.text_section.append(f"    mov eax, dword [{op1}]")

                    if operator == '+':
                        op2_val = op2 if op2.isdigit() else f"dword [{op2}]"
                        self.text_section.append(f"    add eax, {op2_val}")
                    elif operator == '*':
                        op2_val = op2 if op2.isdigit() else f"dword [{op2}]"
                        self.text_section.append(f"    imul eax, {op2_val}")
                    elif operator == '>':
                        op2_val = op2 if op2.isdigit() else f"dword [{op2}]"
                        self.text_section.append(f"    cmp eax, {op2_val}")
                        self.text_section.append(f"    setg al")      
                        self.text_section.append(f"    movzx eax, al") 
                    
                    self.text_section.append(f"    mov dword [{left}], eax")

        self.text_section.extend([
            "",
            "    ; --- Incheiere program ---",
            "    mov eax, 0",
            "    pop rbp",
            "    ret"
        ])

    def get_asm(self):
        return "\n".join(self.data_section + [""] + self.bss_section + [""] + self.text_section)

if __name__ == '__main__':
    ir_mock_output = [
        "x = 10",
        "t1 = x * 2",
        "t2 = t1 + 5",
        "y = t2",
        "z = 14",
        "t3 = y > 20",
        "ifFalse t3 goto L1",
        "print y",
        "L1:"
    ]

    asm_gen = ASMGenerator(ir_mock_output)
    asm_gen.generate()
    
    print(asm_gen.get_asm())