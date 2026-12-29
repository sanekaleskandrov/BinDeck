// Copy the entire resident loader out of the application's address space
// before using its stack or clearing BSS. No calls into the previous loader.
    .section .payload,"a"
code:
    .incbin "text.bin"
data:
    .incbin "data.bin"
end:
    .section .entry,"ax"
    .begin no-transform
    .align 4
src: .word code
mid: .word data
lim: .word end
dst: .word 0x403cb800
ram: .word 0x3fcdf000
go:  .word LOADER_ENTRY
    .global stage
stage:
    rsil a2,15
    l32r a3,src
    l32r a4,mid
    l32r a5,dst
1:  l32i a6,a3,0
    s32i a6,a5,0
    addi a3,a3,4
    addi a5,a5,4
    bne a3,a4,1b
    l32r a4,lim
    l32r a5,ram
2:  l32i a6,a3,0
    s32i a6,a5,0
    addi a3,a3,4
    addi a5,a5,4
    bne a3,a4,2b
    memw
    isync
    l32r a2,go
    jx a2
    .end no-transform
