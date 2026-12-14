"""
Bài 2: Mô phỏng các hệ mật mã thay thế (Substitution Ciphers)
- Đơn bảng chữ cái trên Z36: Shift, Multiplicative (K=9), Affine (7, 8)
- Đa bảng chữ cái: Vigenere, Autokey (Z36), Hill (Z26)

Phần "Thư viện toán học" lấy từ Bài 1.

"""
import sys

# =====================================================================
# PHẦN A: THƯ VIỆN TOÁN HỌC (rút gọn từ Bài 1)
# =====================================================================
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


def extended_gcd(a, b):
    """Trả về (g, s, t) thỏa s*a + t*b = g = gcd(a, b)."""
    check_int(a, b)
    r1, r2, s1, s2, t1, t2 = a, b, 1, 0, 0, 1
    while r2 != 0:
        q = r1 // r2
        r1, r2 = r2, r1 - q * r2
        s1, s2 = s2, s1 - q * s2
        t1, t2 = t2, t1 - q * t2
    if r1 < 0:
        r1, s1, t1 = -r1, -s1, -t1
    return r1, s1, t1


def gcd(a, b):
    """Ước số chung lớn nhất."""
    return extended_gcd(a, b)[0]


def mod_inverse(a, n):
    """Nghịch đảo nhân của a theo mod n (ném ValueError nếu không tồn tại)."""
    check_modulus(n)
    g, s, _ = extended_gcd(a % n, n)
    if g != 1:
        raise ValueError(f"{a} không có nghịch đảo mod {n} vì gcd({a % n}, {n}) = {g}")
    return s % n


def minor(A, i, j):
    """Ma trận con sau khi bỏ hàng i, cột j."""
    return [row[:j] + row[j + 1:] for k, row in enumerate(A) if k != i]


def determinant(A):
    """Định thức, khai triển Laplace theo hàng đầu."""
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


# =====================================================================
# PHẦN B: ÁNH XẠ KÝ TỰ  <->  SỐ
# =====================================================================
ALPHA36 = "abcdefghijklmnopqrstuvwxyz0123456789"   # a..z -> 0..25, 0..9 -> 26..35
ALPHA26 = ALPHA36[:26]                             # chỉ chữ cái, dùng cho Hill


def alphabet_for(n):
    """Bảng chữ cái tương ứng với modulo n (n = 26 -> chữ cái, n = 36 -> chữ + số)."""
    check_int(n)
    if not 2 <= n <= len(ALPHA36):
        raise ValueError(f"n phải từ 2 đến {len(ALPHA36)} (bảng ánh xạ chỉ có "
                         f"{len(ALPHA36)} ký tự)")
    return ALPHA36[:n]


def normalize(text, alphabet):
    """Chuẩn hóa: bỏ khoảng trắng, đưa về chữ thường, báo lỗi nếu có ký tự lạ."""
    if not isinstance(text, str):
        raise TypeError("Văn bản phải là chuỗi")
    clean = "".join(text.split()).lower()
    if not clean:
        raise ValueError("Văn bản rỗng")
    bad = sorted({c for c in clean if c not in alphabet})
    if bad:
        raise ValueError(f"Ký tự không thuộc bảng chữ cái: {bad}")
    return clean


def to_nums(text, alphabet=ALPHA36):
    """Chuỗi -> danh sách số theo bảng ánh xạ."""
    return [alphabet.index(c) for c in normalize(text, alphabet)]


def to_text(nums, alphabet=ALPHA36):
    """Danh sách số -> chuỗi."""
    return "".join(alphabet[x % len(alphabet)] for x in nums)


# =====================================================================
# PHẦN C: MẬT MÃ ĐƠN BẢNG CHỮ CÁI (Monoalphabetic) trên Z36
# =====================================================================
N36 = len(ALPHA36)  # 36


def shift_encrypt(text, k, n=N36):
    """Mật mã cộng: c = (p + k) mod n."""
    A = alphabet_for(n)
    check_int(k)
    return to_text([(p + k) % n for p in to_nums(text, A)], A)


def shift_decrypt(text, k, n=N36):
    """Giải mã cộng: p = (c - k) mod n."""
    A = alphabet_for(n)
    check_int(k)
    return to_text([(c - k) % n for c in to_nums(text, A)], A)


def mult_encrypt(text, k, n=N36):
    """
    Mật mã nhân: c = (p * k) mod n.
    Phép mã hóa luôn thực hiện được với mọi k. Nếu gcd(k, n) != 1 thì ánh xạ
    không đơn ánh (nhiều ký tự rõ cho cùng một ký tự mã) nên không thể giải mã
    duy nhất; khi đó hàm chỉ in cảnh báo chứ không từ chối.
    """
    A = alphabet_for(n)
    check_int(k)
    if gcd(k, n) != 1:
        print(f"  [CẢNH BÁO] gcd({k}, {n}) = {gcd(k, n)} != 1: "
              f"khóa không thuộc Z{n}*, bản mã sẽ không giải mã duy nhất")
    return to_text([(p * k) % n for p in to_nums(text, A)], A)


def mult_decrypt(text, k, n=N36):
    """Giải mã nhân: p = (c * k^-1) mod n."""
    A = alphabet_for(n)
    check_int(k)
    k_inv = mod_inverse(k, n)
    return to_text([(c * k_inv) % n for c in to_nums(text, A)], A)


def affine_encrypt(text, k1, k2, n=N36):
    """Mật mã Affine: c = (k1 * p + k2) mod n. k1 phải thuộc Zn*."""
    A = alphabet_for(n)
    check_int(k1, k2)
    mod_inverse(k1, n)
    return to_text([(k1 * p + k2) % n for p in to_nums(text, A)], A)


def affine_decrypt(text, k1, k2, n=N36):
    """Giải mã Affine: p = k1^-1 * (c - k2) mod n."""
    A = alphabet_for(n)
    check_int(k1, k2)
    k1_inv = mod_inverse(k1, n)
    return to_text([(k1_inv * (c - k2)) % n for c in to_nums(text, A)], A)


# =====================================================================
# PHẦN D: MẬT MÃ ĐA BẢNG CHỮ CÁI (Polyalphabetic)
# =====================================================================
def vigenere_encrypt(text, key, n=N36):
    """Vigenere: dòng khóa là khóa lặp lại; c_i = (p_i + k_(i mod |key|)) mod n."""
    A = alphabet_for(n)
    p, k = to_nums(text, A), to_nums(key, A)
    return to_text([(p[i] + k[i % len(k)]) % n for i in range(len(p))], A)


def vigenere_decrypt(text, key, n=N36):
    """Giải mã Vigenere: p_i = (c_i - k_(i mod |key|)) mod n."""
    A = alphabet_for(n)
    c, k = to_nums(text, A), to_nums(key, A)
    return to_text([(c[i] - k[i % len(k)]) % n for i in range(len(c))], A)


def autokey_encrypt(text, key, n=N36):
    """
    Autokey: dòng khóa = khóa ban đầu + chính bản rõ (dịch phải).
    Autokey sử dụng bản rõ nối tiếp vào khóa ban đầu, không lặp khóa tuần hoàn 
    như Vigenere và hạn chế nhược điểm của phép phân tích Kasiski cổ điển.
    """
    A = alphabet_for(n)
    p, k = to_nums(text, A), to_nums(key, A)
    stream = (k + p)[:len(p)]
    return to_text([(p[i] + stream[i]) % n for i in range(len(p))], A)


def autokey_decrypt(text, key, n=N36):
    """Giải mã Autokey: mỗi ký tự bản rõ vừa tìm được lại trở thành khóa cho ký tự sau."""
    A = alphabet_for(n)
    c, stream = to_nums(text, A), to_nums(key, A)
    p = []
    for i in range(len(c)):
        p.append((c[i] - stream[i]) % n)
        stream.append(p[-1])  # nối bản rõ vừa giải mã vào dòng khóa
    return to_text(p, A)


def keystream_autokey(text, key, n=N36):
    """Trả về dòng khóa Autokey dạng chuỗi (để quan sát/so sánh với Vigenere)."""
    A = alphabet_for(n)
    p, k = to_nums(text, A), to_nums(key, A)
    return to_text((k + p)[:len(p)], A)


def keystream_vigenere(text, key, n=N36):
    """Trả về dòng khóa Vigenere dạng chuỗi."""
    A = alphabet_for(n)
    length, k = len(normalize(text, A)), to_nums(key, A)
    return to_text([k[i % len(k)] for i in range(length)], A)


# ---------------------------- Hill (Z26) ----------------------------
def hill_key_from_string(key, m):
    """Tạo ma trận m x m từ chuỗi m*m chữ cái (điền theo hàng)."""
    nums = to_nums(key, ALPHA26)
    if len(nums) != m * m:
        raise ValueError(f"Khóa cần đúng {m * m} chữ cái cho ma trận {m}x{m}")
    return [nums[i * m:(i + 1) * m] for i in range(m)]


def check_hill_key(K, n=26):
    """Từ chối ma trận khóa không có nghịch đảo nhân trong Z26."""
    check_square(K)
    if not is_invertible(K, n):
        det = determinant(K) % n
        raise ValueError(f"Khóa Hill bị từ chối: det = {det}, "
                         f"gcd({det}, {n}) = {gcd(det, n)} != 1 "
                         f"(ma trận không có nghịch đảo trong Z{n})")


def hill_process(text, K, n=26, pad=None):
    """
    Nhân từng khối (cột) m ký tự với ma trận K: C = K * P (mod n).
    pad: ký tự đệm khi thiếu khối (dùng khi mã hóa). pad=None -> không đệm,
    độ dài văn bản bắt buộc chia hết cho m (dùng khi giải mã).
    """
    m = len(K)
    nums = to_nums(text, ALPHA26)
    if len(nums) % m:
        if pad is None:
            raise ValueError(f"Độ dài văn bản ({len(nums)}) phải chia hết cho "
                             f"kích thước khối m = {m}")
        nums += [ALPHA26.index(pad)] * (-len(nums) % m)   # đệm cho đủ khối
    out = []
    for i in range(0, len(nums), m):
        block = [[x] for x in nums[i:i + m]]   # vector cột
        out += [row[0] for row in mat_mul(K, block, n)]
    return to_text(out, ALPHA26)


def hill_encrypt(text, K, pad="x"):
    """Mã hóa Hill khối m (bản rõ được đệm bằng 'pad' nếu thiếu khối)."""
    check_hill_key(K)
    pad = normalize(pad, ALPHA26)

    if len(pad) != 1:
        raise ValueError("Ký tự đệm phải có đúng 1 chữ cái.")
    return hill_process(text, K, pad=pad)


def hill_decrypt(text, K):
    """Giải mã Hill bằng K^-1 mod 26. Không đệm: bản mã phải đủ khối
    (kết quả có thể còn ký tự đệm của lúc mã hóa)."""
    check_hill_key(K)
    return hill_process(text, matrix_inverse(K, 26))


# =====================================================================
# PHẦN E: KIỂM THỬ & GIAO DIỆN
# =====================================================================
def run(label, func, *args):
    """Chạy một test case, in kết quả hoặc thông báo lỗi."""
    try:
        print(f"{label:<34} -> {func(*args)}")
    except (ValueError, TypeError) as e:
        print(f"{label:<34} -> LỖI: {e}")


def demo():
    msg = "Hello World 2024"
    print(f"Bản rõ: {msg!r}  (chuẩn hóa: {normalize(msg, ALPHA36)})\n")

    print("=== 1. Shift (Z36), k = 3 ===")
    c = shift_encrypt(msg, 3)
    run("Mã hóa", shift_encrypt, msg, 3)
    run("Giải mã", shift_decrypt, c, 3)

    print("\n=== 2. Multiplicative (Z36), K = 9 ===")
    c9 = mult_encrypt(msg, 9)
    print(f"{'Mã hóa với K=9':<34} -> {c9}")
    print(f"  gcd(9, 36) = {gcd(9, 36)} != 1: K=9 không thuộc Z36*, hàm không đơn ánh,\n"
          f"  vd 'a'(0) và 'e'(4) đều ra 'a' vì 9*4 = 36 = 0 mod 36")
    run("Mã hóa 'a' và 'e' với K=9", lambda: (mult_encrypt("a", 9), mult_encrypt("e", 9)))
    run("Giải mã với K=9", mult_decrypt, c9, 9)
    print(f"  Z36* = {[x for x in range(36) if gcd(x, 36) == 1]}")
    run("Mã hóa với K=5 (hợp lệ)", mult_encrypt, msg, 5)
    run("Giải mã với K=5", mult_decrypt, mult_encrypt(msg, 5), 5)
    run("K=9 trên Z26 (hợp lệ)", mult_encrypt, "hello", 9, 26)

    print("\n--- Kiểm tra đồng bộ modulo n và bảng chữ cái ---")
    run("Shift n=26, văn bản có số", shift_encrypt, "abc9", 3, 26)
    run("Shift n=26, chữ cái", shift_encrypt, "xyz", 3, 26)
    run("Vigenere n=26, khóa có số", vigenere_encrypt, "hello", "k3y", 26)
    run("n=40 (ngoài bảng)", shift_encrypt, "abc", 3, 40)
    for n in (26, 36):
        t = "attackatdawn" if n == 26 else "attack2024dawn"
        ok = (autokey_decrypt(autokey_encrypt(t, "key", n), "key", n) == t
              and vigenere_decrypt(vigenere_encrypt(t, "key", n), "key", n) == t
              and affine_decrypt(affine_encrypt(t, 7, 8, n), 7, 8, n) == t)
        print(f"{'Khứ hồi n=' + str(n):<34} -> {'OK' if ok else 'SAI'}")

    print("\n=== 3. Affine (Z36), (K1, K2) = (7, 8) ===")
    c = affine_encrypt(msg, 7, 8)
    run("Mã hóa", affine_encrypt, msg, 7, 8)
    run("Giải mã", affine_decrypt, c, 7, 8)
    print(f"  7^-1 mod 36 = {mod_inverse(7, 36)}")

    print("\n=== 4. Vigenere vs Autokey (Z36), khóa 'key7' ===")
    print("Dòng khóa Vigenere:", keystream_vigenere(msg, "key7"))
    print("Dòng khóa Autokey :", keystream_autokey(msg, "key7"))
    cv, ca = vigenere_encrypt(msg, "key7"), autokey_encrypt(msg, "key7")
    run("Vigenere mã hóa", vigenere_encrypt, msg, "key7")
    run("Vigenere giải mã", vigenere_decrypt, cv, "key7")
    run("Autokey mã hóa", autokey_encrypt, msg, "key7")
    run("Autokey giải mã", autokey_decrypt, ca, "key7")

    print("\n=== 5. Hill (Z26) ===")
    for K in ([[3, 3], [2, 5]], [[6, 24, 1], [13, 16, 10], [20, 17, 15]],
              [[2, 4], [6, 8]]):
        print("K =", K)
        try:
            c = hill_encrypt("help", K) if len(K) == 2 else hill_encrypt("act", K)
            p = "help" if len(K) == 2 else "act"
            print(f"  '{p}' -> {c} -> {hill_decrypt(c, K)}")
        except ValueError as e:
            print("  LỖI:", e)
    run("Khóa dạng chuỗi 'ddcf' (m=2)", lambda: hill_key_from_string("ddcf", 2))
    run("Giải mã bản mã lẻ khối", hill_decrypt, "hia", [[3, 3], [2, 5]])
    run("Ký tự số trong Hill", hill_encrypt, "abc1", [[3, 3], [2, 5]])


def interactive():
    """Menu nhập tay."""
    menu = ("1. Shift  2. Multiplicative  3. Affine  4. Vigenere  "
            "5. Autokey  6. Hill  0. Thoát")
    while True:
        print("\n" + menu)
        try:
            ch = input("Chọn: ").strip()
            if ch == "0":
                break
            if ch not in ("1", "2", "3", "4", "5", "6") or not ch:
                print("Lựa chọn không hợp lệ")
                continue
            mode = input("Mã hóa (e) hay giải mã (d)? ").strip().lower()
            if mode not in ("e", "d"):
                raise ValueError("Chỉ nhận 'e' hoặc 'd'")
            enc = mode == "e"
            text = input("Văn bản: ")
            if ch == "1":
                k = int(input("Khóa k: "))
                print((shift_encrypt if enc else shift_decrypt)(text, k))
            elif ch == "2":
                k = int(input("Khóa K: "))
                print((mult_encrypt if enc else mult_decrypt)(text, k))
            elif ch == "3":
                k1, k2 = int(input("Khóa K1: ")), int(input("Khóa K2: "))
                print((affine_encrypt if enc else affine_decrypt)(text, k1, k2))
            elif ch in ("4", "5"):
                key = input("Khóa (chuỗi): ")
                f = {("4", True): vigenere_encrypt, ("4", False): vigenere_decrypt,
                     ("5", True): autokey_encrypt, ("5", False): autokey_decrypt}
                print(f[(ch, enc)](text, key))
            else:
                m = int(input("Cấp ma trận m: "))
                if not 1 <= m <= 6:
                    raise ValueError("m phải từ 1 đến 6")
                K = [[int(x) for x in input(f"Hàng {i + 1}: ").split()]
                     for i in range(m)]
                print((hill_encrypt if enc else hill_decrypt)(text, K))
        except (ValueError, TypeError) as e:
            print("LỖI:", e)
        except EOFError:
            break


if __name__ == "__main__":
    interactive() if sys.argv[1:] == ["nhap"] else demo()
