import csv
import math
import subprocess
import sys
from pathlib import Path

TEST_VECTORS = {
    "test1": [0, 1, 4, 9, 16, 25, 36, 49, 64, 81],

    "test2": [100, 121, 144, 169, 196,
              225, 256, 289, 324, 361],

    "test3": [2, 3, 5, 8, 15,
              24, 26, 50, 99, 200]
}

SOURCE_ADDRESS = 0

RESULT_ADDRESS = 200

VECTOR_SIZE = 10


def create_program(filename, vector):
    """
    Создаёт CSV-программу для ассемблера.
    """

    with open(filename, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)

        writer.writerow(["command", "b", "c"])

        for i, value in enumerate(vector):

            source_address = SOURCE_ADDRESS + i

            result_address = RESULT_ADDRESS + i

            writer.writerow(["load", 0, value])
            writer.writerow(["store", 0, source_address])
            writer.writerow(["load", 1, source_address])

            writer.writerow(["read", 1, 2])

            writer.writerow(["load", 3, result_address])
            writer.writerow(["sqrt", 3, 2])


def run_command(arguments):
    """
    Запускает внешнюю программу и проверяет её код завершения.
    """

    subprocess.run(
        [sys.executable, *arguments],
        check=True
    )
def read_dump(filename):
    """
    Читает дамп памяти из CSV.
    Возвращает словарь:
    адрес -> значение
    """

    result = {}

    with open(filename, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            address = int(row["address"])
            value = int(row["value"])

            result[address] = value

    return result


def check_result(vector, source_dump, result_dump):
    """
    Проверяет исходный и результирующий векторы.
    """

    expected = [math.isqrt(value) for value in vector]

    for i in range(VECTOR_SIZE):
        source_address = SOURCE_ADDRESS + i
        result_address = RESULT_ADDRESS + i
        actual_source = source_dump.get(source_address)
        actual_result = result_dump.get(result_address)

        if actual_source != vector[i]:
            raise AssertionError(
                f"Ошибка исходного вектора по адресу "
                f"{source_address}: ожидалось {vector[i]}, "
                f"получено {actual_source}"
            )

        if actual_result != expected[i]:
            raise AssertionError(
                f"Ошибка результата по адресу "
                f"{result_address}: ожидалось {expected[i]}, "
                f"получено {actual_result}"
            )

    print("Исходный вектор:", vector)
    print("Ожидаемый результат:", expected)

    actual = [
        result_dump[RESULT_ADDRESS + i]
        for i in range(VECTOR_SIZE)
    ]

    print("Полученный результат:", actual)
    print("Проверка пройдена успешно!")


def main():

    for name, vector in TEST_VECTORS.items():

        print(f"\n========== {name} ==========")

        source_file = f"{name}.csv"
        binary_file = f"{name}.bin"

        source_dump_file = f"{name}_source_dump.csv"
        result_dump_file = f"{name}_result_dump.csv"
        create_program(source_file, vector)

        run_command([
            "assembler.py",
            source_file,
            binary_file
        ])
        run_command([
            "interpreter.py",
            binary_file,
            source_dump_file,
            "--range",
            str(SOURCE_ADDRESS),
            str(SOURCE_ADDRESS + VECTOR_SIZE - 1)
        ])
        run_command([
            "interpreter.py",
            binary_file,
            result_dump_file,
            "--range",
            str(RESULT_ADDRESS),
            str(RESULT_ADDRESS + VECTOR_SIZE - 1)
        ])
        source_dump = read_dump(source_dump_file)
        result_dump = read_dump(result_dump_file)
        check_result(
            vector,
            source_dump,
            result_dump
        )
    print("\nВсе три тестовые программы проверены!")
if __name__ == "__main__":
    main()