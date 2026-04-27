import os
import platform
import subprocess

class Linker:
    def __init__(self, asm_code, output_filename="program"):
        self.asm_code = asm_code
        self.output_filename = output_filename
        self.os_name = platform.system()

    def build_executable(self):
        asm_filename = f"{self.output_filename}.asm"
        with open(asm_filename, "w") as f:
            f.write(self.asm_code)
        print(f"[1] Codul Assembly a fost salvat în: {asm_filename}")

        if self.os_name == "Windows":
            obj_filename = f"{self.output_filename}.obj"
            exe_filename = f"{self.output_filename}.exe"
            nasm_format = "win64"
        else: 
            obj_filename = f"{self.output_filename}.o"
            exe_filename = f"{self.output_filename}"
            nasm_format = "elf64"

        print(f"[2] Asamblăm codul folosind NASM ({nasm_format})...")
        nasm_cmd = ["nasm", "-f", nasm_format, asm_filename, "-o", obj_filename]
        try:
            subprocess.run(nasm_cmd, check=True)
        except FileNotFoundError:
            print("EROARE: NASM nu este instalat sau nu este adăugat în PATH.")
            return False
        except subprocess.CalledProcessError as e:
            print(f"EROARE la asamblarea NASM: {e}")
            return False

        print("[3] Linkăm executabilul folosind GCC...")
        gcc_cmd = ["gcc", obj_filename, "-o", exe_filename, "-no-pie"]
        try:
            subprocess.run(gcc_cmd, check=True)
            print(f"\nSUCCES! Executabilul a fost creat: {exe_filename}")
            print(f"Îl poți rula din terminal tastând: ./{exe_filename}" if self.os_name != "Windows" else f"Îl poți rula tastând: {exe_filename}")
            return True
        except FileNotFoundError:
            print("EROARE: GCC nu este instalat sau nu este adăugat în PATH.")
            return False
        except subprocess.CalledProcessError as e:
            print(f"EROARE la linkarea cu GCC: {e}")
            return False

if __name__ == '__main__':
    if platform.system() == 'Windows':
        sample_asm_code = """
section .data
    fmt db "%d", 10, 0
section .text
    extern printf
    global main
main:
    ; reserve 32 bytes of shadow space and align stack
    sub rsp, 40
    lea rcx, [rel fmt]
    mov edx, 42
    xor eax, eax
    call printf
    xor eax, eax
    add rsp, 40
    ret
"""
    else:
        sample_asm_code = """
section .data
    fmt db "%d", 10, 0
section .text
    global main
    extern printf
main:
    push rbp
    mov rbp, rsp
    
    ; print 42
    mov rdi, fmt
    mov esi, 42
    xor eax, eax
    call printf
    
    mov eax, 0
    pop rbp
    ret
"""

    builder = Linker(sample_asm_code, "test_minilang")
    builder.build_executable()