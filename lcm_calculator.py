from functools import reduce
import math

DEFAULT_NUMBERS = (6, 3, 14, 56)


def main():
    raw = input("Integers separated by spaces [6 3 14 56]: ")

    try:
        numbers = parse_numbers(raw)
        display_result(numbers)
    except ValueError as error:
        print(f"Error: {error}")


def display_result(numbers):
    lcm = least_common_multiple(numbers)

    print(f"\nLCM = {lcm}")
    print(f"GCD = {greatest_common_divisor(numbers)}")

    print_multiples(numbers, lcm)
    print_steps(numbers)


def greatest_common_divisor(numbers):
    values = validate_numbers(numbers)
    return reduce(math.gcd, values, 0)


def least_common_multiple(numbers):
    values = validate_numbers(numbers)
    return reduce(combine_lcm, values, 1)


def print_multiples(numbers, value):
    if not value:
        return

    print("\nCommon multiple check:")

    for num in numbers:
        multiplier = value // num
        print(f"{num} × {multiplier} = {value}")


def print_steps(numbers):
    print("\nStep-by-step calculation:")

    calculations = build_lcm_steps(numbers)

    if not calculations:
        first = numbers[0]
        print(f"LCM = |{first}| = {abs(first)}")

    for i, (x, y, gcd, lcm) in enumerate(calculations, start=1):
        if x != 0 and y != 0:
            print(f"{i}. GCD({x}, {y}) = {gcd}")
            print(f"   LCM = |{x} × {y}| / {gcd} = {lcm}")

            if x == lcm:
                print(f"   {y} already divides the running LCM.")
        else:
            print(f"{i}. LCM({x}, {y}) = 0")


def combine_lcm(a, b):
    gcd = math.gcd(b, a)

    if gcd == 0:
        return 0

    return abs(b * (a // gcd))


def build_lcm_steps(numbers):
    values = validate_numbers(numbers)

    steps = []
    running = abs(values[0])

    for value in values[1:]:
        gcd = math.gcd(value, running)
        result = combine_lcm(running, value)

        steps.append((running, value, gcd, result))
        running = result

    return steps


def parse_numbers(raw):
    if raw.strip():
        parts = raw.replace(",", " ").split()
        return [int(value) for value in parts]

    return list(DEFAULT_NUMBERS)


def validate_numbers(numbers):
    values = tuple(numbers)

    if len(values) == 0:
        raise ValueError("Supply at least one integer.")

    if not all(type(value) is int for value in values):
        raise ValueError("All values must be integers.")

    return values


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nExited.")
