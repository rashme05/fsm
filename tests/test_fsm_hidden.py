from __future__ import annotations

import os
from pathlib import Path

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge
from cocotb_tools.runner import get_runner


@cocotb.test()
async def fsm_edge_case_test(dut):
    """Test FSM behavior when valid drops unexpectedly"""

    clock = Clock(dut.clk, 10, unit="us")
    cocotb.start_soon(clock.start(start_high=False))

    dut.rst.value = 1
    dut.valid.value = 0
    dut.ready.value = 0

    await RisingEdge(dut.clk)
    dut.rst.value = 0

    # Step 1: valid = 1 → go to BUSY
    dut.valid.value = 1
    await RisingEdge(dut.clk)

    # Step 2: valid drops unexpectedly
    dut.valid.value = 0
    await RisingEdge(dut.clk)

    # Step 3: ready asserted
    dut.ready.value = 1
    await RisingEdge(dut.clk)

    # FSM should NOT assert done (should have gone back to IDLE)
    assert dut.done.value == 0, "FSM incorrectly asserted done after valid dropped"


def test_fsm_hidden_runner():
    sim = os.getenv("SIM", "icarus")

    proj_path = Path(__file__).resolve().parent.parent

    sources = [proj_path / "sources/fsm.sv"]

    runner = get_runner(sim)
    runner.build(
        sources=sources,
        hdl_toplevel="fsm",
        always=True,
    )

    runner.test(hdl_toplevel="fsm", test_module="test_fsm_hidden")
