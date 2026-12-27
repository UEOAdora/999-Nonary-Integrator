ENTRY(mixer)
SECTIONS {
 . = 0x023af100; .scale : { KEEP(*(.scale)) } . = 0x023af200;
 .main : { *(.entry) *(.text*) *(.rodata*) *(.data*) *(.bss*) }
 . = 0x023afe80; .keys : { KEEP(*(.keys)) }
 /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) }
}
