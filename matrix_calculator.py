import numpy as np

OPERATIONS = {
    "1": "add",
    "2": "subtract",
    "3": "multiply",
    "4": "scalar",
    "5": "determinant",
    "7": "transpose",
    "8": "inverse",
    "9": "rref"
}


def read_positive_int(prompt):
    while True:
        try:
            number = int(input(prompt).strip())

            if 0 < number:
                return number

        except ValueError:
            pass

        print("Enter a whole number greater than 0.")


def parse_row(raw, cols):
    numbers = list(map(float, raw.split()))

    if cols != len(numbers) or not np.all(np.isfinite(numbers)):
        raise ValueError(f"Enter exactly {cols} valid numbers.")

    return numbers


def input_matrix(name):
    values = []

    rows = read_positive_int(
        f"Enter the rows in matrix {name}: "
    )

    cols = read_positive_int(
        f"Enter the columns in matrix {name}: "
    )

    for index in range(1, rows + 1):
        while True:
            try:
                raw = input(
                    f"{name}, row {index} ({cols} numbers): "
                )

                row = parse_row(raw, cols)

            except ValueError:
                print(f"Enter exactly {cols} valid numbers.")
                continue

            values.append(row)
            break

    return np.array(values, dtype=float)


def read_float(prompt):
    while True:
        try:
            number = float(input(prompt).strip())

            if np.isfinite(number):
                return number

        except ValueError:
            pass

        print("Enter a finite number.")


def print_matrix(value):
    if not isinstance(value, np.ndarray):
        print(f"{value:.6g}")
        return

    print(np.array2string(
        value,
        suppress_small=True,
        precision=4
    ))


def require_matching(a, b):
    if b is None or b.shape != a.shape:
        raise ValueError("Matrices must have matching dimensions.")


def require_square(a):
    if a.shape[1] != a.shape[0]:
        raise ValueError("The matrix must be square.")


def calculate(operation, a, b=None, scalar=None):
    if operation == "transpose":
        return a.T

    if operation == "rref":
        result, _ = row_reduce(a)
        return result

    if operation == "scalar":
        return scalar * a

    if operation == "multiply":
        if b is None or b.shape[0] != a.shape[1]:
            raise ValueError("Columns of A must equal rows of B.")

        return a @ b

    if operation in ("inverse", "determinant"):
        require_square(a)

        if operation == "inverse":
            try:
                return np.linalg.inv(a)

            except np.linalg.LinAlgError as error:
                raise ValueError(
                    "The matrix is singular and has no inverse."
                ) from error

        return float(np.linalg.det(a))

    if operation in ("subtract", "add"):
        require_matching(a, b)

        if operation == "subtract":
            return a - b

        return b + a

    raise ValueError("Unknown operation.")


def row_reduce(matrix, tolerance=1e-10):
    pivots = []
    pivot = 0

    result = np.array(matrix, copy=True, dtype=float)
    row_count, col_count = result.shape

    scale = np.max(np.abs(result)) if result.size else 0

    if scale == 0:
        return result, pivots

    result /= scale

    for column in range(col_count):
        if row_count == pivot:
            break

        candidate = np.argmax(
            np.abs(result[pivot:, column])
        ) + pivot

        if tolerance >= abs(result[candidate, column]):
            continue

        result[[candidate, pivot]] = result[[pivot, candidate]]

        result[pivot] /= result[pivot, column]

        for index in range(row_count):
            if pivot == index:
                continue

            factor = result[index, column]

            result[index] -= result[pivot] * factor
            result[index, column] = 0.0

        pivots.append(column)
        pivot += 1

    result[tolerance >= np.abs(result)] = 0.0

    return result, pivots


class MatrixCalculator:

    def __init__(self, a, b):
        self.matrices = dict(A=a, B=b)

    def run(self):
        while True:
            self.show_matrices()
            self.show_menu()

            choice = input("Choice: ").strip()

            if choice == "0":
                print("Goodbye!")
                return

            if choice == "6":
                self.reset_matrix()
                continue

            if choice not in OPERATIONS:
                print("Unknown choice.")
                continue

            try:
                result = self.perform_operation(choice)

                print("\nResult:")
                print_matrix(result)

                if not isinstance(result, np.ndarray):
                    input("\nPress Enter to continue...")
                else:
                    self.store_result(result)

            except (np.linalg.LinAlgError, ValueError) as error:
                print(f"Error: {error}")
                input("\nPress Enter to continue...")

    def perform_operation(self, choice):
        operation = OPERATIONS[choice]

        if operation == "multiply":
            return self.multiply()

        if operation in ("subtract", "add"):
            b = self.matrices["B"]
            a = self.matrices["A"]

            return calculate(operation, a, b)

        _, selected = self.choose_matrix()

        if operation == "rref":
            result, pivots = row_reduce(selected)

            rank = len(pivots)
            columns = ", ".join(str(1 + p) for p in pivots)

            print(f"\nNumerical rank: {rank}")
            print(f"Pivot columns: {columns or 'None'}")

            return result

        scalar = None

        if operation == "scalar":
            scalar = read_float("Scalar: ")

        return calculate(
            operation,
            selected,
            scalar=scalar
        )

    def multiply(self):
        while True:
            order = input(
                "Multiply A*B or B*A? [1/2]: "
            ).strip()

            if order == "1":
                first, second = "A", "B"
                break

            if order == "2":
                second, first = "A", "B"
                break

            print("Choose 1 or 2.")

        return calculate(
            "multiply",
            self.matrices[first],
            self.matrices[second]
        )

    def choose_matrix(self):
        while True:
            name = input("Choose A or B: ").strip().upper()

            if name not in self.matrices:
                print("Please enter A or B.")
                continue

            return name, self.matrices[name]

    def reset_matrix(self):
        name, _ = self.choose_matrix()

        updated = input_matrix(name)
        self.matrices[name] = updated

        print(f"Matrix {name} updated.")

    def store_result(self, result):
        if not isinstance(result, np.ndarray):
            return

        if not np.isfinite(result).all():
            print("Result contains non-finite values and cannot be stored.")
            return

        while True:
            name = input(
                "Save result to A or B? [Enter to skip]: "
            ).strip().upper()

            if name == "":
                break

            if name not in self.matrices:
                print("Enter A, B, or press Enter to skip.")
                continue

            self.matrices[name] = result.copy()
            print(f"Result saved to matrix {name}.")
            break

    def show_matrices(self):
        for name in self.matrices:
            matrix = self.matrices[name]
            rows, cols = matrix.shape

            print(f"\n{name} ({rows} × {cols}) =")
            print_matrix(matrix)

    def show_menu(self):
        print(
            "\n1 Add  2 Subtract  3 Multiply\n"
            "4 Scalar  5 Determinant  6 Reset matrix\n"
            "7 Transpose  8 Inverse  9 RREF\n"
            "0 Exit"
        )


def main():
    print(
        "\nMATRIX CALCULATOR\n"
        "Enter both matrices. Either one can be changed later."
    )

    first = input_matrix("A")
    second = input_matrix("B")

    MatrixCalculator(first, second).run()


if __name__ == "__main__":
    try:
        main()

    except (EOFError, KeyboardInterrupt):
        print("\nExited.")
