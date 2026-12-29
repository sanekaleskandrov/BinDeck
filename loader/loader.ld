ENTRY(start)
SECTIONS {
  .iram0.text 0x403cb800 : {
    KEEP(*(.entry))
    *(.literal .literal.* .text .text.*)
    . = ALIGN(16);
    . += 16;
  }
  .dram0.data 0x3fcdf000 : {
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
ASSERT(SIZEOF(.iram0.text) <= 0x3800, "Code would overwrite data")
ASSERT(bss_end <= 0x3fcec000, "Stack collision")
