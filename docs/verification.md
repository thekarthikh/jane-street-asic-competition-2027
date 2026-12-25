# Verification plan and evidence

The verification strategy has two independent layers:

1. The Python reference VM tests instruction semantics, label resolution, arithmetic wraparound, branches, loops, output updates, and timer determinism.
2. RTL tests should drive the same assembled words through the loader and compare pin traces cycle-by-cycle with the reference VM. Protocol monitors should check UART framing, SPI CPOL/CPHA, I2C open-drain legality, and event timestamps.

Current executable evidence in this workspace is limited to the standard-library Python tests because no Verilog simulator is installed. The following commands are intended for the official template container or CI:

```text
python -m unittest discover -s tools -p 'test_*.py'
make -C test
make -C test lint
```

No synthesis, formal proof, GDS, precheck, timing, coverage, or gate-level result is reported until it is run. The formal directory is reserved for assertions once the project is exercised with the IHP-compatible tool image.
