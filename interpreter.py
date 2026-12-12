import argparse
import csv
import math

from pathlib import Path


COMMANDS = {
    9: ("load", 4, 22),
    3: ("read", 2, 5),
    14: ("store", 4, 17),
    16: ("sqrt", 2, 5)
}

REGISTER_COUNT = 32
MEMORY_SIZE = 1024


def decode_instruction(program, pc):
    if pc >= len(program):
        raise ValueError("Выход за пределы программы")

    a = program[pc] & 0b11111

    if a not in COMMANDS:
        raise ValueError(f"Неизвестная команда: {a}")

    name, size, c_bits = COMMANDS[a]

    if pc + size > len(program):
        raise ValueError("Неполная инструкция")

    chunk = program[pc:pc + size]

    number = int.from_bytes(chunk, byteorder="little")

    b = (number >> 5) & 0b11111

    c = (number >> 10) & ((1 << c_bits) - 1)

    return name, size, b, c


def run_program(program):
    registers = [0] * REGISTER_COUNT
    memory = [0] * MEMORY_SIZE

    pc = 0

    def check_address(address):
        if not 0 <= address < MEMORY_SIZE:
            raise ValueError(
                f"Адрес {address} вне диапазона "
                f"0..{MEMORY_SIZE - 1}"
            )

    while pc < len(program):
        name, size, b, c = decode_instruction(program, pc)

        if name == "load":
            registers[b] = c

        elif name == "read":
            address = registers[b]
            check_address(address)

            registers[c] = memory[address]

        elif name == "store":
            address = c
            check_address(address)

            memory[address] = registers[b]

        elif name == "sqrt":
            value = registers[c]

            if value < 0:
                raise ValueError(
                    "Нельзя вычислить квадратный корень "
                    "из отрицательного числа"
                )

            address = registers[b]
            check_address(address)

            result = math.isqrt(value)

            memory[address] = result

        pc += size

    return registers, memory


def save_dump(memory, filename, start, end):
    if not 0 <= start <= end < len(memory):
        raise ValueError(
            f"Диапазон должен находиться "
            f"в пределах 0..{len(memory) - 1}"
        )

    with open(filename, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)

        writer.writerow(["address", "value"])

        for address in range(start, end + 1):
            writer.writerow([address, memory[address]])


def main():
    parser = argparse.ArgumentParser(
        description="Интерпретатор учебной виртуальной машины"
    )

    parser.add_argument(
        "program",
        help="Путь к бинарной программе"
    )

    parser.add_argument(
        "dump",
        help="Путь к CSV-файлу дампа памяти"
    )

    parser.add_argument(
        "--range",
        dest="dump_range",
        nargs=2,
        type=int,
        required=True,
        metavar=("start", "end"),
        help="Начальный и конечный адреса дампа"
    )

    options = parser.parse_args()

    try:
        start, end = options.dump_range

        program = Path(options.program).read_bytes()

        registers, memory = run_program(program)

        save_dump(memory, options.dump, start, end)

        print("Программа успешно выполнена")
        print(f"Дамп памяти сохранён: {options.dump}")

    except (OSError, ValueError, OverflowError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()