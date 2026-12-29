ENTRY(stage)
SECTIONS {
  .iram0.text 0x40378000 : { *(.entry) . = ALIGN(16); . += 16; }
  .dram0.data 0x3fc90000 : { *(.payload) . = ALIGN(16); }
  /DISCARD/ : { *(.comment .note.* .xtensa.info .eh_frame .xt.*) }
}
ASSERT(SIZEOF(.dram0.data) < 0x40000, "Payload too large")
