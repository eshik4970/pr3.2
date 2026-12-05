"""Translate YAML programs into machine code."""
import argparse
from pathlib import Path

import yaml

from src.isa import FIELDS, FORMATS, encode


def parse(source):
    """Translate YAML text into a list of instruction fields."""
    rows = yaml.safe_load(source)
    if not isinstance(rows, list):
        raise ValueError('Expected a YAML list')
    commands = []
    for row in rows:
        opcode, _, widths = FORMATS[row['op']]
        fields = FIELDS[:len(widths)]
        if set(row) != {'op', *fields}:
            raise ValueError(f'Invalid fields: {row}')
        command = {'A': opcode, **{f: row[f] for f in fields}}
        encode(command)
        commands.append(command)
    return commands


def assemble(source):
    """Return binary representation of a YAML program."""
    return b''.join(map(encode, parse(source)))


def main():
    """Run the assembler CLI."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--test', action='store_true')
    parser.add_argument('--ir', action='store_true')
    args = parser.parse_args()
    commands = parse(args.source.read_text(encoding='utf-8'))
    chunks = [encode(command) for command in commands]
    if args.ir:
        for command in commands:
            print(', '.join(f'{k}={v}' for k, v in command.items()))
    if args.test:
        for chunk in chunks:
            print(', '.join(f'0x{byte:02X}' for byte in chunk))
    binary = b''.join(chunks)
    args.output.write_bytes(binary)
    print(f'Binary size: {len(binary)} bytes')


if __name__ == '__main__':
    main()
