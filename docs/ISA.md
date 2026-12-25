# LogicLabs ISA

LogicLabs uses 24-bit little-endian instruction words in a 256-word program store. Every ordinary instruction consumes one clock. `DELAY n` consumes its issue cycle plus `n` timer cycles. `WAIT` and `WAIT_EDGE` re-execute until their condition is satisfied. Reset clears all state and all program words; the host must reload the program after power loss or deselection.

| Bits | Field |
|---|---|
| 23:19 | opcode |
| 18:15 | destination/register A |
| 14:11 | register A / source |
| 10:8 | register B (R0–R7 for compact R-type ops) |
| 7:0 | immediate / branch target |

Opcodes 0–23 are `NOP SET MOV ADD SUB AND OR XOR SHL SHR IN WAIT DELAY JMP JZ JNZ LOOP WAIT_EDGE CAPTURE HALT OUT OUT_IO SETDIR XCHG`. Other encodings halt the VM and leave pin outputs unchanged. Registers are eight bits and wrap modulo 256. Branch targets are absolute word addresses.

Examples:

```asm
SET R0, 0x55
OUT R0
DELAY 7
HALT

SET R0, 8
SET R1, 1
again: OUT R0
SHL R0, 1
LOOP R1, again
```

`IN Rn` samples dedicated inputs; `IN Rn, 1` is not currently emitted by the assembler because the compact source syntax uses `IN Rn` for dedicated inputs and firmware can use `WAIT_EDGE` for bidirectional event work. `OUT` updates the dedicated outputs, `OUT_IO` updates bidirectional output data, and `SETDIR` updates the active-high bidirectional output-enable mask. `CAPTURE` copies the free-running 8-bit timestamp. `XCHG` swaps two registers.

## Loading

Hold `ui_in[0]` high for one rising edge per byte while stopped. Drive `uio_in` with the three bytes of each instruction, least significant byte first. The loader auto-increments the word address after byte 2. Assert `ui_in[1]` to run, `ui_in[2]` to halt, and `ui_in[3]` to reset the program counter. Firmware on a host microcontroller can therefore reload a complete image without any extra pins.
