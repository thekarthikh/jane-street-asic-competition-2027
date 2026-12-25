## How it works

LogicLabs is a firmware-programmable deterministic protocol execution engine.
It uses a compact 24-bit instruction format, a cycle timer, programmable
bidirectional GPIO direction, pin sampling, edge waits, timestamp capture and
a byte-stream program loader. UART, SPI, I2C and PS/2 examples run on the same
RTL without fixed protocol controllers.

See the repository README and `docs/ISA.md` for the programming model and
loader contract.

## How to test

Run `python -m unittest discover -s tools -p 'test_*.py'` for the independent
reference model. The GitHub Actions `test` workflow runs the full cocotb RTL
regression with Icarus and stores waveforms and JUnit results.

## External hardware

I2C requires external pull-up resistors. Other demonstrations use the digital
Tiny Tapeout pins directly; level shifting or transceivers may be required for
3.3 V external buses.
