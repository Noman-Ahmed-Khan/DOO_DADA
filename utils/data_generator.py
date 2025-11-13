import random
import os

def generate_closest_pair_data(output_dir="data/closest_pair", base_n=100):
    os.makedirs(output_dir, exist_ok=True)
    for i in range(1, 11):
        count = base_n + i * 10
        path = os.path.join(output_dir, f"points_{i}.txt")
        with open(path, "w") as f:
            for _ in range(count):
                x, y = random.uniform(0, 1000), random.uniform(0, 1000)
                f.write(f"{x:.6f} {y:.6f}\n")

def generate_integer_multiplication_data(output_dir="data/integer_multiplication", base_digits=20):
    os.makedirs(output_dir, exist_ok=True)
    for i in range(1, 11):
        digits = base_digits + i * 10
        num1 = ''.join(str(random.randint(0,9)) for _ in range(digits))
        num2 = ''.join(str(random.randint(0,9)) for _ in range(digits))
        path = os.path.join(output_dir, f"nums_{i}.txt")
        with open(path, "w") as f:
            f.write(f"{num1}\n{num2}\n")

if __name__ == "__main__":
    generate_closest_pair_data()
    generate_integer_multiplication_data()
    print("✅ Generated sample input files.")
