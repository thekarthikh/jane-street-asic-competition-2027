# LogicLabs submission status

Generated 2026-12-25.

## Implemented and locally verified

- Official Tiny Tapeout IHP Verilog template structure imported.
- `info.yaml` configured for `tt_um_logiclabs`, 8×4 tiles, and 60 MHz nominal clock.
- Synthesizable single-engine VM RTL with reset initialization, 256×24 program store, 16×8 register file, loader, GPIO direction control, deterministic delay, pin wait, edge wait, timestamp capture, branches, loops, and fail-safe invalid-opcode halt.
- Python assembler, disassembler, and independent reference VM.
- UART, SPI, I2C, and PS/2 firmware examples.
- Python unit tests pass: 2 tests, 0 failures.
- Python unit tests pass: 3 tests, 0 failures after the audit.
- All four firmware examples assemble successfully.
- JSON configuration parses and RTL structural checks pass.
- Cocotb regression expanded to 9 loader-driven tests covering instruction behavior,
  reset, GPIO direction, UART/SPI/I2C/PS2 waveforms, and seeded differential
  tracing; these tests are configured in `.github/workflows/test.yaml` but have
  not executed locally because no simulator is installed.
- Independent Python toolchain CI added at `.github/workflows/python.yaml`.

## GitHub Actions evidence

Repository: `thekarthikh/jane-street-asic-competition-2027`

- Commit `1810eed092a07592ffcdbc7755fc5e3626e70ec4`.
- Python toolchain workflow run `51723684706`: completed successfully.
- Cocotb/RTL workflow run `51723684529`: completed successfully; the 10-test
  regression passed after fixing the test expectation and read-only sampling.
- Documentation workflow run `51723684375`: completed successfully.
- Official GDS workflow run `51723684326`: still in progress in the LibreLane
  `Build GDS` step at the time of this update. No physical result is claimed.

## Not yet verified

The host has Python and Docker executables, but no running Docker daemon and no local Icarus, Verilator, Yosys, LibreLane, KLayout, Magic, or IHP PDK. The configured GitHub Actions are based on the current official `ttihp27a` template, but this workspace has no LogicLabs GitHub repository/remote or credentials with which to dispatch them. Consequently, this workspace does not claim RTL simulation, lint, synthesis, area, timing, place-and-route, GDS, DRC/LVS, Tiny Tapeout precheck, formal proof, gate-level simulation, or coverage results.

## Required next commands in the official tool environment

```text
python -m unittest discover -s tools -p "test_*.py"
make -C test
make -C test lint
```

Then run the template's GDS workflow/container, retain the generated reports, and update the README and this status file with measured results only. Do not call the design fabrication-ready until precheck and the physical sign-off artifacts are present.

