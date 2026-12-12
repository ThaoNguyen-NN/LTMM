import sys

# ---------- Kiểm tra dữ liệu đầu vào ----------
def check_int(*values):
    """Báo lỗi nếu có giá trị không phải số nguyên."""
    for v in values:
        if not isinstance(v, int) or isinstance(v, bool):
            raise TypeError(f"{v!r} không phải số nguyên")

def check_modulus(n):
    """Modulo hợp lệ phải là số nguyên lớn hơn 1."""
    check_int(n)
    if n <= 1:
        raise ValueError("n phải lớn hơn 1")

def check_square(A):
    """Ma trận phải khác rỗng, vuông và chỉ chứa số nguyên."""
    if not A or any(len(row) != len(A) for row in A):
        raise ValueError("Ma trận phải vuông và khác rỗng")
    check_int(*[x for row in A for x in row])

# ---------- 1. Euclid mở rộng ----------
def extended_gcd(a, b):
    """Trả về (g, s, t) thỏa s*a + t*b = g = gcd(a, b)."""
    check_int(a, b)
    r1, r2, s1, s2, t1, t2 = a, b, 1, 0, 0, 1
    while r2 != 0:
        q = r1 // r2
        r1, r2 = r2, r1 - q * r2
        s1, s2 = s2, s1 - q * s2
        t1, t2 = t2, t1 - q * t2
    if r1 < 0:  # gcd luôn không âm
        r1, s1, t1 = -r1, -s1, -t1
    return r1, s1, t1

def gcd(a, b):
    """Ước số chung lớn nhất."""
    return extended_gcd(a, b)[0]

def mod_inverse(a, n):
    """Nghịch đảo nhân của a theo mod n."""
    check_modulus(n)
    g, s, _ = extended_gcd(a % n, n)
    if g != 1:
        raise ValueError(f"{a} không có nghịch đảo mod {n} vì gcd = {g}")
    return s % n

# ---------- 2. Zn và Zn* ----------
def Zn(n):
    """Tập số dư {0, 1, ..., n-1}."""
    check_modulus(n)
    return list(range(n))

def Zn_star(n):
    """Các phần tử của Zn nguyên tố cùng nhau với n."""
    return [x for x in Zn(n) if gcd(x, n) == 1]

def phi(n):
    """Hàm Phi-Euler: số phần tử của Zn*."""
    return len(Zn_star(n))

def add_mod(a, b, n):
    """Phép cộng trong Zn."""
    check_modulus(n)
    check_int(a, b)
    return (a + b) % n

def sub_mod(a, b, n):
    """Phép trừ trong Zn."""
    check_modulus(n)
    check_int(a, b)
    return (a - b) % n

def mul_mod(a, b, n):
    """Phép nhân trong Zn."""
    check_modulus(n)
    check_int(a, b)
    return (a * b) % n

def div_mod(a, b, n):
    """Phép chia a/b = a * b^-1, chỉ thực hiện được khi b thuộc Zn*."""
    return mul_mod(a, mod_inverse(b, n), n)

# ---------- 3. Ma trận trên Zn ----------
def minor(A, i, j):
    """Ma trận con sau khi bỏ hàng i, cột j."""
    return [row[:j] + row[j + 1:] for k, row in enumerate(A) if k != i]

def determinant(A):
    """Định thức, khai triển Laplace theo hàng đầu (phù hợp m nhỏ)."""
    check_square(A)
    if len(A) == 1:
        return A[0][0]
    return sum((-1) ** j * A[0][j] * determinant(minor(A, 0, j))
               for j in range(len(A)))

def is_invertible(A, n=26):
    """A khả nghịch trên Zn khi và chỉ khi gcd(det(A), n) = 1."""
    check_modulus(n)
    return gcd(determinant(A) % n, n) == 1

def matrix_inverse(A, n=26):
    """A^-1 = det^-1 * adj(A) mod n."""
    check_modulus(n)
    det = determinant(A) % n
    if not is_invertible(A, n):
        raise ValueError(f"Ma trận không khả nghịch: det = {det}, "
                         f"gcd({det}, {n}) = {gcd(det, n)}")
    d = mod_inverse(det, n)
    m = len(A)
    if m == 1:
        return [[d]]
    # Phần tử (i, j) của adj(A) là phần phụ đại số tại (j, i)
    return [[(d * (-1) ** (i + j) * determinant(minor(A, j, i))) % n
             for j in range(m)] for i in range(m)]

def mat_mul(A, B, n=26):
    """Nhân hai ma trận theo mod n."""
    check_modulus(n)
    if not A or not B or not A[0] or not B[0]:
        raise ValueError("Ma trận không được rỗng")
    for M in (A, B):
        if any(len(row) != len(M[0]) for row in M):
            raise ValueError("Các hàng của ma trận phải cùng độ dài")
        check_int(*[x for row in M for x in row])
    if len(A[0]) != len(B):
        raise ValueError("Kích thước hai ma trận không phù hợp")
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) % n
             for j in range(len(B[0]))] for i in range(len(A))]

# ---------- Kiểm thử ----------
def run(label, func, *args):
    """Chạy một test case, in kết quả hoặc thông báo lỗi."""
    try:
        print(f"{label:<28} -> {func(*args)}")
    except (ValueError, TypeError) as e:
        print(f"{label:<28} -> LỖI: {e}")

def demo():
    print("=== 1. Euclid mở rộng ===")
    run("gcd(161, 28)", gcd, 161, 28)
    run("11^-1 mod 26", mod_inverse, 11, 26)
    run("9^-1 mod 36", mod_inverse, 9, 36)
    run("5^-1 mod 1", mod_inverse, 5, 1)

    print("\n=== 2. Zn và Zn* ===")
    for n in (26, 36):
        run(f"Z{n}*", Zn_star, n)
        run(f"phi({n})", phi, n)
    run("20 + 10 mod 26", add_mod, 20, 10, 26)
    run("3 - 10 mod 26", sub_mod, 3, 10, 26)
    run("5 * 7 mod 26", mul_mod, 5, 7, 26)
    run("5 / 7 mod 26", div_mod, 5, 7, 26)
    run("5 / 13 mod 26", div_mod, 5, 13, 26)

    print("\n=== 3. Ma trận trên Z26 ===")
    for A in ([[3, 3], [2, 5]],
              [[6, 24, 1], [13, 16, 10], [20, 17, 15]],
              [[5]],
              [[2, 4], [6, 8]],
              [[1, 2, 3], [4, 5, 6]]):
        print("A =", A)
        run("  det(A)", determinant, A)
        run("  A^-1", matrix_inverse, A)
        try:  # kiểm chứng: A * A^-1 phải là ma trận đơn vị
            print(f"{'  A * A^-1':<28} -> {mat_mul(A, matrix_inverse(A))}")
        except ValueError:
            pass  # lỗi đã được in ở dòng trên

def interactive():
    """Người dùng tự nhập số và ma trận."""
    try:
        a = int(input("Nhập a: "))
        n = int(input("Nhập n: "))
        run(f"{a}^-1 mod {n}", mod_inverse, a, n)
        m = int(input("Cấp ma trận m: "))
        if not 1 <= m <= 6:
            raise ValueError("m phải từ 1 đến 6")
        A = [[int(x) for x in input(f"Hàng {i + 1}: ").split()]
             for i in range(m)]
        run("Ma trận nghịch đảo mod 26", matrix_inverse, A)
    except (ValueError, TypeError, EOFError) as e:
        print("Dữ liệu không hợp lệ:", e)

if __name__ == "__main__":
    interactive() if sys.argv[1:] == ["nhap"] else demo()
