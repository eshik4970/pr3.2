"""Execute variant 5 machine code and export memory as CSV."""
import argparse
import csv
from pathlib import Path

from src.isa import BY_CODE, decode

REGISTER_COUNT = 32
MEMORY_SIZE = 1 << 28


class Machine:
    """Separate program memory, sparse data memory and registers."""

    def __init__(self):
        self.registers = [0] * REGISTER_COUNT
        self.memory = {}

    def read(self, address):
        """Read a memory cell, initially zero."""
        self.check_address(address)
        return self.memory.get(address, 0)

    def write(self, address, value):
        """Write a value to a data memory cell."""
        self.check_address(address)
        self.memory[address] = value

    @staticmethod
    def check_address(address):
        """Reject addresses outside the address space."""
        if not 0 <= address < MEMORY_SIZE:
            raise ValueError(f'Invalid memory address: {address}')

    def execute(self, command):
        """Execute one decoded instruction."""
        op = BY_CODE[command['A']]
        b, c = command['B'], command['C']
        if op == 'LOAD':
            self.registers[b] = c
        elif op == 'READ':
            address = self.registers[b] + command['D']
            self.registers[c] = self.read(address)
        elif op == 'WRITE':
            self.write(c, self.registers[b])
        elif op == 'NOT':
            self.write(c, ~self.read(b))

    def run(self, program):
        """Decode and execute instructions until end of program."""
        pc = 0
        while pc < len(program):
            command, pc = decode(program, pc)
            self.execute(command)

    def dump(self, path, start, end):
        """Export an inclusive address range to CSV."""
        self.check_address(start)
        self.check_address(end)
        if start > end:
            raise ValueError('Invalid dump range')
        with path.open('w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['address', 'value'])
            for address in range(start, end + 1):
                writer.writerow([address, self.read(address)])


def main():
    """Run the interpreter CLI."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('start', type=int)
    parser.add_argument('end', type=int)
    args = parser.parse_args()
    machine = Machine()
    machine.run(args.binary.read_bytes())
    machine.dump(args.output, args.start, args.end)


if __name__ == '__main__':
    main()
