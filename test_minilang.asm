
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
