import re

class Token:
    def __init__(self, type, value, line):
        self.type = type
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Token({self.type}, '{self.value}', Line: {self.line})"


class Lexer:
    def __init__(self, code):
        self.code = code
        self.tokens = []
        
        self.keywords = {'int', 'float', 'bool', 'if', 'while', 'print', 'true', 'false'}
        
        self.token_specification = [
            ('FLOAT',    r'\d+\.\d+'),                     
            ('INT',      r'\d+'),                          
            ('ID',       r'[a-zA-Z_][a-zA-Z0-9_]*'),      
            ('COMPARE',  r'==|!=|<=|>=|<|>'),              
            ('LOGICAL',  r'&&|\|\||!'),                    
            ('ASSIGN',   r'='),                            
            ('ARITH',    r'[+\-*/%]'),                     
            ('LPAREN',   r'\('),                           
            ('RPAREN',   r'\)'),                           
            ('LBRACE',   r'\{'),                           
            ('RBRACE',   r'\}'),                           
            ('SEMI',     r';'),                            
            ('COMMENT',  r'//.*'),                         
            ('NEWLINE',  r'\n'),                           
            ('SKIP',     r'[ \t\r]+'),                     
            ('MISMATCH', r'.'),                            
        ]
        
        self.regex = '|'.join('(?P<%s>%s)' % pair for pair in self.token_specification)

    def tokenize(self):
        line_num = 1
        
        for match in re.finditer(self.regex, self.code):
            kind = match.lastgroup
            value = match.group()
            
            if kind == 'NEWLINE':
                line_num += 1
            
            elif kind == 'SKIP' or kind == 'COMMENT':
                continue
            
            elif kind == 'MISMATCH':
                raise RuntimeError(f"Eroare lexicala: Caracter neasteptat '{value}' la linia {line_num}")
            
            else:
                if kind == 'ID' and value in self.keywords:
                    kind = 'KEYWORD'
                
                self.tokens.append(Token(kind, value, line_num))
                
        return self.tokens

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
    
    for token in tokens:
        print(token)