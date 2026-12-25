"""Cocotb regression for the real LogicLabs top level.

The tests use the public byte-stream loader, so they exercise the same path a
demo-board host uses rather than poking internal memory or registers.
"""
import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, ReadOnly
from logiclabs import assemble, VM

RUN, HALT, PC_RESET, LOAD = 2, 4, 8, 1

async def reset(dut):
    dut.ena.value = 1; dut.ui_in.value = 0; dut.uio_in.value = 0; dut.rst_n.value = 0
    await ClockCycles(dut.clk, 3); dut.rst_n.value = 1; await ClockCycles(dut.clk, 1)

async def load(dut, words):
    for word in words:
        for byte in (word & 255, (word >> 8) & 255, (word >> 16) & 255):
            dut.uio_in.value = byte; dut.ui_in.value = LOAD
            await ClockCycles(dut.clk, 1); dut.ui_in.value = 0
            await ClockCycles(dut.clk, 1)

async def run_program(dut, source, cycles=100):
    words = assemble(source); await load(dut, words)
    dut.ui_in.value = RUN; await ClockCycles(dut.clk, 1); dut.ui_in.value = 0
    await ClockCycles(dut.clk, cycles)

@cocotb.test()
async def test_reset_and_loader(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start()); await reset(dut)
    assert int(dut.uo_out.value) == 0 and int(dut.uio_out.value) == 0 and int(dut.uio_oe.value) == 0
    await run_program(dut, "SET R0, 0x5a\nOUT R0\nHALT")
    assert int(dut.uo_out.value) == 0x5a

@cocotb.test()
async def test_alu_registers_and_outputs(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start()); await reset(dut)
    await run_program(dut, "SET R0, 0x0f\nSET R1, 1\nADD R0, R0, R1\nXOR R0, R0, R1\nOUT R0\nSET R2, 0xa5\nOUT_IO R2\nSET R3, 0xff\nSETDIR R3\nHALT")
    assert int(dut.uo_out.value) == 0x11
    assert int(dut.uio_out.value) == 0xa5 and int(dut.uio_oe.value) == 0xff

@cocotb.test()
async def test_branches_loop_and_delay(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start()); await reset(dut)
    await run_program(dut, "SET R0, 3\nSET R1, 1\nagain: SUB R0, R0, R1\nJNZ R0, again\nOUT R0\nDELAY 5\nHALT", 40)
    assert int(dut.uo_out.value) == 0

@cocotb.test()
async def test_remaining_instruction_matrix(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start()); await reset(dut)
    await run_program(dut, "SET R0, 1\nSET R1, 2\nXCHG R0, R1\nSHL R0, 1\nSHR R0, 1\nOUT R0\nCAPTURE R2\nOUT R2\nHALT", 30)
    assert int(dut.uo_out.value) != 0

@cocotb.test()
async def test_jmp_jz_and_bidirectional_input(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start()); await reset(dut)
    await load(dut, assemble("SET R0, 0\nJZ R0, good\nSET R0, 0xee\ngood: IN R1, 1\nOUT R1\nJMP done\nSET R1, 0xff\ndone: HALT"))
    dut.ui_in.value=RUN; dut.uio_in.value=0x3c; await ClockCycles(dut.clk,1); dut.ui_in.value=0
    await ClockCycles(dut.clk,20)
    assert int(dut.uo_out.value)==0x3c

@cocotb.test()
async def test_input_wait_and_edge(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start()); await reset(dut)
    words = assemble("SET R1, 0x80\nWAIT R1, 0\nIN R0\nOUT R0\nHALT"); await load(dut, words)
    dut.ui_in.value = RUN; await ClockCycles(dut.clk, 1); dut.ui_in.value = 0
    await ClockCycles(dut.clk, 5); dut.ui_in.value = 0x80; await ClockCycles(dut.clk, 5); dut.ui_in.value = 0
    assert int(dut.uo_out.value) == 0x80

@cocotb.test()
async def test_uart_pin_waveform(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start()); await reset(dut)
    await load(dut, assemble(Path(__file__).parents[1].joinpath("firmware/uart_tx.asm").read_text()))
    dut.ui_in.value = RUN; await ClockCycles(dut.clk, 1); dut.ui_in.value = 0
    observed=[]
    for _ in range(140):
        await ClockCycles(dut.clk, 1); observed.append(int(dut.uo_out.value) & 1)
    assert 0 in observed and 1 in observed
    assert observed[-1] == 1

@cocotb.test()
async def test_spi_direction_and_clock(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start()); await reset(dut)
    await load(dut, assemble(Path(__file__).parents[1].joinpath("firmware/spi_mode0.asm").read_text()))
    dut.ui_in.value = RUN; await ClockCycles(dut.clk, 1); dut.ui_in.value = 0
    samples=[]
    for _ in range(160):
        await ClockCycles(dut.clk, 1); samples.append((int(dut.uo_out.value)&1, int(dut.uio_out.value)&1))
    assert int(dut.uio_oe.value) & 1
    rising=sum(1 for a,b in zip(samples,samples[1:]) if a[0]==0 and b[0]==1)
    assert rising == 8

@cocotb.test()
async def test_i2c_open_drain_and_ps2_edge(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start()); await reset(dut)
    await load(dut, assemble(Path(__file__).parents[1].joinpath("firmware/i2c_start_stop.asm").read_text()))
    dut.ui_in.value = RUN; await ClockCycles(dut.clk, 1); dut.ui_in.value = 0
    observed=[]
    for _ in range(40): await ClockCycles(dut.clk, 1); observed.append(int(dut.uio_oe.value)&3)
    assert 0 in observed and 3 in observed
    await reset(dut)
    await load(dut, assemble(Path(__file__).parents[1].joinpath("firmware/ps2_rx.asm").read_text()))
    dut.ui_in.value = RUN; await ClockCycles(dut.clk, 1); dut.ui_in.value = 0
    dut.uio_in.value = 1; await ClockCycles(dut.clk, 5); dut.uio_in.value = 0
    await ClockCycles(dut.clk, 5)
    assert int(dut.uo_out.value) != 0

@cocotb.test()
async def test_randomized_differential_trace(dut):
    """Compare pin-visible behavior against the independent Python VM."""
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start()); await reset(dut)
    rng = random.Random(0x4C4F474943)  # fixed, published regression seed
    source=[]
    for _ in range(20):
        rd=rng.randrange(4); ra=rng.randrange(4); rb=rng.randrange(4)
        choice=rng.randrange(7)
        if choice == 0: source.append(f"SET R{rd}, {rng.randrange(256)}")
        elif choice == 1: source.append(f"MOV R{rd}, R{ra}")
        elif choice == 2: source.append(f"ADD R{rd}, R{ra}, R{rb}")
        elif choice == 3: source.append(f"SUB R{rd}, R{ra}, R{rb}")
        elif choice == 4: source.append(f"XOR R{rd}, R{ra}, R{rb}")
        elif choice == 5: source.append(f"OUT R{rd}")
        else: source.append(f"OUT_IO R{rd}")
    source += ["SET R0, 0xa5", "OUT R0", "HALT"]
    words=assemble("\n".join(source)); await load(dut, words)
    model=VM(); model.mem[:len(words)]=words
    dut.ui_in.value=RUN; await ClockCycles(dut.clk,1); dut.ui_in.value=0
    for _ in range(80):
        model.step(0,0); await ClockCycles(dut.clk,1); await ReadOnly()
        assert int(dut.uo_out.value)==model.out
        assert int(dut.uio_out.value)==model.io_out
        assert int(dut.uio_oe.value)==model.io_oe

