# LogicLabs — programmable protocol emulator

LogicLabs is an open-source Tiny Tapeout IHP CMOS5L design for the Jane Street Protocol Emulator ASIC Competition. It is a compact firmware-programmable execution engine rather than a collection of fixed UART/SPI/I2C peripherals. New pin protocols are sequences of VM instructions loaded after fabrication.

The current baseline targets the official 8×4 allocation and 60 MHz nominal clock. It has a 24-bit × 256-word instruction store, sixteen 8-bit registers, deterministic single-cycle execution, a cycle timer, programmable direction control, pin sampling, edge waiting, timestamp capture, and a byte-stream program loader. UART, SPI, I2C, and PS/2 demonstration programs are included as firmware examples; the RTL contains no protocol-specific controller.

## Reproduce the software baseline

```text
python -m unittest discover -s tools -p 'test_*.py'
python tools/logiclabs.py firmware/uart_tx.asm
python tools/logiclabs.py firmware/uart_tx.asm > uart.hex
```

The reference model is deliberately separate from the RTL organization and is used for instruction-level differential tests. The official Tiny Tapeout workflows remain under `.github/workflows`; run them in the template container or GitHub Actions when the IHP/LibreLane toolchain is available.

## Status and engineering honesty

This repository was initialized from the official `ttihp-verilog-template` main branch. In this environment Python and Docker are available, but Icarus, Verilator, Yosys, LibreLane, KLayout, Magic, and the IHP PDK are not installed. Therefore no local synthesis, place-and-route, GDS, DRC/LVS, precheck, gate-level simulation, or coverage result is claimed yet. The next sign-off step is to execute the template container/workflow, inspect mapped area and timing, then resize memory/features based on measured results.

## Design choices

The differentiator is a small deterministic VM with firmware-visible timing and event primitives: `DELAY`, `WAIT`, `WAIT_EDGE`, and `CAPTURE` allow protocols to be expressed as event/timing programs, while `SETDIR` and `OUT_IO` support open-drain and half-duplex buses. A single engine is the baseline because it minimizes area and verification surface; concurrency is deferred until physical results show margin.

See [docs/ISA.md](docs/ISA.md) for the complete encoding and loader contract. See [docs/verification.md](docs/verification.md) for the verification plan and current evidence.

