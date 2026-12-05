"""Instruction formats for variant 5."""
FORMATS = {
    'LOAD': (83, 3, (5, 9)),
    'READ': (40, 4, (5, 5, 11)),
    'WRITE': (77, 5, (5, 28)),
    'NOT': (5, 8, (28, 28)),
}
OPCODE_BITS = 7
OPCODE_MASK = (1 << OPCODE_BITS) - 1
FIELDS = 'BCD'
BY_CODE = {v[0]: k for k, v in FORMATS.items()}


def encode(command):
    """Pack validated fields into little-endian bytes."""
    opcode, size, widths = FORMATS[BY_CODE[command['A']]]
    value, shift = opcode, OPCODE_BITS
    for field, width in zip(FIELDS, widths):
        operand = command[field]
        if type(operand) is not int or not 0 <= operand < (1 << width):
            raise ValueError(f'Invalid field {field}: {operand}')
        value |= operand << shift
        shift += width
    return value.to_bytes(size, 'little')


def decode(program, pc):
    """Decode one instruction and return it with the next offset."""
    opcode = program[pc] & OPCODE_MASK
    if opcode not in BY_CODE:
        raise ValueError(f'Unknown opcode: {opcode}')
    _, size, widths = FORMATS[BY_CODE[opcode]]
    if pc + size > len(program):
        raise ValueError('Truncated instruction')
    value = int.from_bytes(program[pc:pc + size], 'little')
    command, shift = {'A': opcode}, OPCODE_BITS
    for field, width in zip(FIELDS, widths):
        command[field] = (value >> shift) & ((1 << width) - 1)
        shift += width
    return command, pc + size
