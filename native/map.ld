ENTRY(entry)
SECTIONS {
 . = 0x023b0000;
 .main : { *(.entry) *(.text*) *(.rodata*) *(.data*) }
 /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) }
}
