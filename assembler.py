import argparse
import csv

from pathlib import Path

commands = {
    "load": (9, 4, 22),
    "read": (3, 2, 5),
    "store": (14, 4, 17),
    "sqrt": (16, 2, 5)
}

def parse_program(path):

    instructions = []

    with open(path, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.DictReader(file)

        if reader.fieldnames != ["command", "b", "c"]:
            raise ValueError(
                "Заголовок CSV должен быть: command,b,c"
            )

        for line_number, row in enumerate(reader, start=2):

            if None in row or any(value is None for value in row.values()):
                raise ValueError(
                    f"Неверное количество полей в строке {line_number}"
                )

            try:
                command = row["command"].strip().lower()
                b = int(row["b"])
                c = int(row["c"])

            except (ValueError, TypeError, AttributeError) as error:
                raise ValueError(
                    f"Некорректные данные в строке {line_number}"
                ) from error

            if command not in commands:
                raise ValueError(
                    f"Неизвестная команда '{command}' "
                    f"в строке {line_number}"
                )

            a, size, c_bits = commands[command]

            if not 0 <= b < 32:
                raise ValueError(
                    f"Поле B должно быть от 0 до 31 "
                    f"(строка {line_number})"
                )

            if not 0 <= c < 2 ** c_bits:
                raise ValueError(
                    f"Поле C не помещается в {c_bits} бит "
                    f"(строка {line_number})"
                )

            instruction = {
                "command": command,
                "a": a,
                "b": b,
                "c": c,
                "size": size
            }

            instructions.append(instruction)

    return instructions
def encode_instruction(instruction):
    a = instruction["a"]
    b = instruction["b"]
    c = instruction["c"]
    size = instruction["size"]

    number = a | (b << 5) | (c << 10)

    binary = number.to_bytes(
        size,
        byteorder="little"
    )

    return binary

def assemble(instructions):

    result = bytearray()

    for instruction in instructions:

        binary = encode_instruction(instruction)

        result.extend(binary)

    return bytes(result)


def format_bytes(data):

    return ", ".join(
        f"0x{byte:02X}" for byte in data
    )

def main():

    parser = argparse.ArgumentParser(
        description="Ассемблер учебной виртуальной машины"
    )

    parser.add_argument(
        "source",
        help="Путь к исходному CSV-файлу"
    )

    parser.add_argument(
        "output",
        help="Путь к двоичному файлу"
    )

    parser.add_argument(
        "--test",
        action="store_true",
        help="Вывод инструкций и машинного кода"
    )

    options = parser.parse_args()

    try:
        instructions = parse_program(options.source)
        binary = assemble(instructions)
        output_path = Path(options.output)

        output_path.write_bytes(binary)
        print(f"Двоичный файл: {output_path}")

        print(
            f"Размер двоичного файла: "
            f"{output_path.stat().st_size} байт"
        )
        if options.test:

            print("\nИнструкции:")

            for instruction in instructions:

                print(
                    f"{instruction['command']}: "
                    f"A={instruction['a']}, "
                    f"B={instruction['b']}, "
                    f"C={instruction['c']}"
                )

                data = encode_instruction(instruction)

                print(
                    f"Байты: {format_bytes(data)}"
                )

            print("\nВся программа в байтах:")

            print(format_bytes(binary))

    except (OSError, UnicodeError, ValueError, csv.Error) as error:

        parser.exit(
            1,
            f"Ошибка: {error}\n"
        )


if __name__ == "__main__":
    main()