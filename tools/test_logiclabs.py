import unittest
from logiclabs import assemble, VM, OPS

class TestToolchain(unittest.TestCase):
    def test_labels_and_loop(self):
        p=assemble('SET R0, 3\nSET R1, 1\nloop: SUB R0, R0, R1\nJNZ R0, loop\nOUT R0\nHALT')
        vm=VM(); vm.mem[:len(p)]=p
        for _ in range(30): vm.step()
        self.assertTrue(vm.halted); self.assertEqual(vm.out,0)
    def test_delay_is_deterministic(self):
        p=assemble('SET R0, 0x5a\nOUT R0\nDELAY 3\nHALT'); vm=VM(); vm.mem[:len(p)]=p
        for _ in range(4): vm.step()
        self.assertEqual(vm.out,0x5a); self.assertFalse(vm.halted)
        for _ in range(3): vm.step()
        self.assertTrue(vm.halted)
    def test_wrap_and_invalid_halt(self):
        p=assemble('SET R0, 255\nSET R1, 1\nADD R0, R0, R1\nOUT R0\nHALT')
        vm=VM(); vm.mem[:len(p)]=p
        for _ in range(8): vm.step()
        self.assertEqual(vm.out,0)
        vm=VM(); vm.mem[0]=31 << 19; vm.step(); self.assertTrue(vm.halted)
if __name__=='__main__': unittest.main()
