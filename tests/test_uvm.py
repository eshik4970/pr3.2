"""Specification and execution tests."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.assembler import assemble, parse
from src.interpreter import Machine
from src.isa import decode, encode

EXAMPLES = Path(__file__).resolve().parents[1] / 'examples'


def source(name):
    """Load a sample program."""
    return (EXAMPLES / f'{name}.yaml').read_text(encoding='utf-8')


class UvmTests(unittest.TestCase):
    """Verify instruction formats and execution."""

    def test_ir(self):
        self.assertEqual(parse(source('spec')), [
            {'A': 83, 'B': 3, 'C': 452},
            {'A': 40, 'B': 1, 'C': 16, 'D': 55},
            {'A': 77, 'B': 0, 'C': 632},
            {'A': 5, 'B': 537, 'C': 651},
        ])

    def test_binary(self):
        expected = bytes.fromhex(
            'D3 41 1C A8 00 6F 00 4D 80 27 00 00 '
            '85 0C 01 00 58 14 00 00'
        )
        self.assertEqual(assemble(source('spec')), expected)

    def test_roundtrip(self):
        for command in parse(source('spec')):
            binary = encode(command)
            self.assertEqual(decode(binary, 0), (command, len(binary)))

    def test_copy(self):
        machine = Machine()
        machine.run(assemble(source('copy')))
        self.assertEqual([machine.read(i) for i in range(200, 203)],
                         [12, 34, 56])

    def test_alu(self):
        machine = Machine()
        machine.run(assemble(source('alu')))
        self.assertEqual(machine.read(200), -6)

    def test_vectors(self):
        vectors = [list(range(9)), list(range(10, 100, 10)),
                   [0, 1, 2, 7, 15, 31, 63, 255, 511]]
        for number, values in enumerate(vectors, 1):
            machine = Machine()
            machine.run(assemble(source(f'vector{number}')))
            self.assertEqual([machine.read(i) for i in range(100, 109)],
                             values)
            self.assertEqual([machine.read(i) for i in range(200, 209)],
                             [-v - 1 for v in values])

    def test_csv(self):
        machine = Machine()
        machine.run(assemble(source('alu')))
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'dump.csv'
            machine.dump(path, 200, 201)
            self.assertEqual(path.read_text(), 'address,value\n200,-6\n201,0\n')

    def test_invalid_constant(self):
        with self.assertRaises(ValueError):
            assemble('- {op: LOAD, B: 0, C: 512}')

    def test_truncated(self):
        with self.assertRaises(ValueError):
            decode(bytes([83]), 0)


if __name__ == '__main__':
    unittest.main()
