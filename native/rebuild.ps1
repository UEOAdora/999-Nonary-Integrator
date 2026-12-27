$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
 foreach ($variant in @("normal","alltest")) {
 foreach ($region in @("JP","USA")) {
 $output=if($region -eq "JP"){"../menu.arm"}else{"../usa.arm"}
 $flag="-DNORMAL"
 if($variant -eq "alltest"){$flag="-DTEST";$output=$output.Replace(".arm","-alltest.arm")}
 zig cc "-D$region" $flag -target arm-freestanding-eabi -mcpu=arm946e_s -marm -Oz -ffreestanding -fno-builtin -nostdlib '-Wl,-e,entry' '-Wl,-T,map.ld' map23.c -o menu.elf
 if($LASTEXITCODE){throw 'compile'}
 zig objcopy -O binary menu.elf $output
 if($LASTEXITCODE){throw 'objcopy'}
 }
 }
 zig cc '-Wl,-u,scale' '-Wl,-u,poll_keys' -target arm-freestanding-eabi -mcpu=arm946e_s -marm -Oz -ffreestanding -fno-builtin -nostdlib '-Wl,-e,mixer' '-Wl,-T,mixer.ld' mixer.c -o mixer.elf
 if($LASTEXITCODE){throw 'compile mixer'}
 zig objcopy -O binary mixer.elf ../mixer.arm
 if($LASTEXITCODE){throw 'objcopy mixer'}
}finally{Pop-Location}
