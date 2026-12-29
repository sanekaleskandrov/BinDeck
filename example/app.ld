ENTRY(start)
SECTIONS {
  .iram0.text 0x40374000 : {
    KEEP(*(.entry))
    *(.literal .literal.* .text .text.*)
    . = ALIGN(16);
    . += 16;
  }
  .dram0.data MAX(0x3fc88000,ADDR(.iram0.text) + SIZEOF(.iram0.text) - 0x6f0000) : {
    *(.rodata .rodata.* .data .data.* .sdata .sdata.*)
    . = ALIGN(16);
  }
  .bss (NOLOAD) : ALIGN(16) {
    bss_start = .;
    *(.bss .bss.* .sbss .sbss.* COMMON)
    . = ALIGN(16);
    bss_end = .;
  }
  /DISCARD/ : { *(.comment .note.* .xtensa.info .eh_frame .xt.*) }
}
ASSERT(ADDR(.dram0.data)+SIZEOF(.dram0.data)<=0x3fcdb700,"Image exceeds BinDeck RAM")
ASSERT(bss_end<=0x3fcec000,"Stack collision")
