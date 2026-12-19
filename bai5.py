import sys
import time

# ======================= CÁC BẢNG HOÁN VỊ / S-BOX =======================
IP = [58, 50, 42, 34, 26, 18, 10, 2, 60, 52, 44, 36, 28, 20, 12, 4,
      62, 54, 46, 38, 30, 22, 14, 6, 64, 56, 48, 40, 32, 24, 16, 8,
      57, 49, 41, 33, 25, 17, 9, 1, 59, 51, 43, 35, 27, 19, 11, 3,
      61, 53, 45, 37, 29, 21, 13, 5, 63, 55, 47, 39, 31, 23, 15, 7]

FP = [40, 8, 48, 16, 56, 24, 64, 32, 39, 7, 47, 15, 55, 23, 63, 31,
      38, 6, 46, 14, 54, 22, 62, 30, 37, 5, 45, 13, 53, 21, 61, 29,
      36, 4, 44, 12, 52, 20, 60, 28, 35, 3, 43, 11, 51, 19, 59, 27,
      34, 2, 42, 10, 50, 18, 58, 26, 33, 1, 41, 9, 49, 17, 57, 25]

EXPANSION = [32, 1, 2, 3, 4, 5, 4, 5, 6, 7, 8, 9,
             8, 9, 10, 11, 12, 13, 12, 13, 14, 15, 16, 17,
             16, 17, 18, 19, 20, 21, 20, 21, 22, 23, 24, 25,
             24, 25, 26, 27, 28, 29, 28, 29, 30, 31, 32, 1]

P_BOX = [16, 7, 20, 21, 29, 12, 28, 17, 1, 15, 23, 26, 5, 18, 31, 10,
         2, 8, 24, 14, 32, 27, 3, 9, 19, 13, 30, 6, 22, 11, 4, 25]

# Parity drop: 64 bit -> 56 bit
PC1 = [57, 49, 41, 33, 25, 17, 9, 1, 58, 50, 42, 34, 26, 18,
       10, 2, 59, 51, 43, 35, 27, 19, 11, 3, 60, 52, 44, 36,
       63, 55, 47, 39, 31, 23, 15, 7, 62, 54, 46, 38, 30, 22,
       14, 6, 61, 53, 45, 37, 29, 21, 13, 5, 28, 20, 12, 4]

# Compression P-box: 56 bit -> 48 bit
PC2 = [14, 17, 11, 24, 1, 5, 3, 28, 15, 6, 21, 10,
       23, 19, 12, 4, 26, 8, 16, 7, 27, 20, 13, 2,
       41, 52, 31, 37, 47, 55, 30, 40, 51, 45, 33, 48,
       44, 49, 39, 56, 34, 53, 46, 42, 50, 36, 29, 32]

# Bảng Shifting: vòng 1, 2, 9, 16 dịch 1 bit; còn lại dịch 2 bit
SHIFTS = [1, 1, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1]

S_BOXES = [
    [[14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7],
     [0, 15, 7, 4, 14, 2, 13, 1, 10, 6, 12, 11, 9, 5, 3, 8],
     [4, 1, 14, 8, 13, 6, 2, 11, 15, 12, 9, 7, 3, 10, 5, 0],
     [15, 12, 8, 2, 4, 9, 1, 7, 5, 11, 3, 14, 10, 0, 6, 13]],
    [[15, 1, 8, 14, 6, 11, 3, 4, 9, 7, 2, 13, 12, 0, 5, 10],
     [3, 13, 4, 7, 15, 2, 8, 14, 12, 0, 1, 10, 6, 9, 11, 5],
     [0, 14, 7, 11, 10, 4, 13, 1, 5, 8, 12, 6, 9, 3, 2, 15],
     [13, 8, 10, 1, 3, 15, 4, 2, 11, 6, 7, 12, 0, 5, 14, 9]],
    [[10, 0, 9, 14, 6, 3, 15, 5, 1, 13, 12, 7, 11, 4, 2, 8],
     [13, 7, 0, 9, 3, 4, 6, 10, 2, 8, 5, 14, 12, 11, 15, 1],
     [13, 6, 4, 9, 8, 15, 3, 0, 11, 1, 2, 12, 5, 10, 14, 7],
     [1, 10, 13, 0, 6, 9, 8, 7, 4, 15, 14, 3, 11, 5, 2, 12]],
    [[7, 13, 14, 3, 0, 6, 9, 10, 1, 2, 8, 5, 11, 12, 4, 15],
     [13, 8, 11, 5, 6, 15, 0, 3, 4, 7, 2, 12, 1, 10, 14, 9],
     [10, 6, 9, 0, 12, 11, 7, 13, 15, 1, 3, 14, 5, 2, 8, 4],
     [3, 15, 0, 6, 10, 1, 13, 8, 9, 4, 5, 11, 12, 7, 2, 14]],
    [[2, 12, 4, 1, 7, 10, 11, 6, 8, 5, 3, 15, 13, 0, 14, 9],
     [14, 11, 2, 12, 4, 7, 13, 1, 5, 0, 15, 10, 3, 9, 8, 6],
     [4, 2, 1, 11, 10, 13, 7, 8, 15, 9, 12, 5, 6, 3, 0, 14],
     [11, 8, 12, 7, 1, 14, 2, 13, 6, 15, 0, 9, 10, 4, 5, 3]],
    [[12, 1, 10, 15, 9, 2, 6, 8, 0, 13, 3, 4, 14, 7, 5, 11],
     [10, 15, 4, 2, 7, 12, 9, 5, 6, 1, 13, 14, 0, 11, 3, 8],
     [9, 14, 15, 5, 2, 8, 12, 3, 7, 0, 4, 10, 1, 13, 11, 6],
     [4, 3, 2, 12, 9, 5, 15, 10, 11, 14, 1, 7, 6, 0, 8, 13]],
    [[4, 11, 2, 14, 15, 0, 8, 13, 3, 12, 9, 7, 5, 10, 6, 1],
     [13, 0, 11, 7, 4, 9, 1, 10, 14, 3, 5, 12, 2, 15, 8, 6],
     [1, 4, 11, 13, 12, 3, 7, 14, 10, 15, 6, 8, 0, 5, 9, 2],
     [6, 11, 13, 8, 1, 4, 10, 7, 9, 5, 0, 15, 14, 2, 3, 12]],
    [[13, 2, 8, 4, 6, 15, 11, 1, 10, 9, 3, 14, 5, 0, 12, 7],
     [1, 15, 13, 8, 10, 3, 7, 4, 12, 5, 6, 11, 0, 14, 9, 2],
     [7, 11, 4, 1, 9, 12, 14, 2, 0, 6, 10, 13, 15, 3, 5, 8],
     [2, 1, 14, 7, 4, 10, 8, 13, 15, 12, 9, 0, 3, 5, 6, 11]],
]

# HÀM TIỆN ÍCH
def hex_to_bits(h, nbits=64):
    """Chuỗi hex -> list bit. Báo lỗi nếu sai định dạng hoặc sai độ dài."""
    if not isinstance(h, str):
        raise TypeError("Đầu vào phải là chuỗi hex")
    h = h.replace(" ", "")
    if len(h) * 4 != nbits:
        raise ValueError(f"Cần đúng {nbits // 4} ký tự hex ({nbits} bit), nhận {len(h)}")
    try:
        value = int(h, 16)
    except ValueError:
        raise ValueError(f"'{h}' chứa ký tự không phải hex") from None
    return [(value >> (nbits - 1 - i)) & 1 for i in range(nbits)]

def bits_to_hex(bits):
    """List bit -> chuỗi hex in hoa."""
    value = 0
    for b in bits:
        value = (value << 1) | b
    return f"{value:0{len(bits) // 4}X}"

def permute(bits, table):
    """Hoán vị/chọn bit theo bảng (chỉ số bắt đầu từ 1)."""
    return [bits[i - 1] for i in table]

def xor(a, b):
    return [x ^ y for x, y in zip(a, b)]

def shift_left(bits, n):
    """Dịch trái vòng n bit."""
    return bits[n:] + bits[:n]

# SINH KHÓA VÒNG
def generate_round_keys(key_bits):
    """64 bit khóa -> Parity drop (56) -> chia C, D (28+28)
    -> mỗi vòng: Shift left -> Compression P-box -> khóa vòng 48 bit."""
    cipher_key = permute(key_bits, PC1)
    c, d = cipher_key[:28], cipher_key[28:]
    round_keys = []
    for shift in SHIFTS:
        c, d = shift_left(c, shift), shift_left(d, shift)
        round_keys.append(permute(c + d, PC2))
    return round_keys

# HÀM F VÀ S-BOX
def sbox_substitute(bits48):
    """8 nhóm 6 bit -> 8 nhóm 4 bit. Hàng = bit đầu & bit cuối, cột = 4 bit giữa."""
    out = []
    for i in range(8):
        b = bits48[6 * i:6 * i + 6]
        row = (b[0] << 1) | b[5]
        col = (b[1] << 3) | (b[2] << 2) | (b[3] << 1) | b[4]
        val = S_BOXES[i][row][col]
        out += [(val >> 3) & 1, (val >> 2) & 1, (val >> 1) & 1, val & 1]
    return out

def feistel_f(right, round_key):
    """Hàm F: Expansion (32->48) -> XOR khóa vòng -> S-box (48->32) -> P-box."""
    expanded = permute(right, EXPANSION)
    mixed = xor(expanded, round_key)
    return permute(sbox_substitute(mixed), P_BOX)

# MÃ HÓA / GIẢI MÃ
def des_block(block_bits, round_keys, verbose=False):
    """Xử lý một khối 64 bit. Giải mã = dùng cùng hàm với khóa vòng đảo ngược."""
    bits = permute(block_bits, IP)
    left, right = bits[:32], bits[32:]
    for i, rk in enumerate(round_keys, 1):
        left, right = right, xor(left, feistel_f(right, rk))
        if verbose:
            print(f"  Vòng {i:2}: L={bits_to_hex(left)} R={bits_to_hex(right)} K={bits_to_hex(rk)}")
    # Vòng cuối không hoán đổi L, R: ghép R16 || L16 rồi qua FP
    return permute(right + left, FP)

def des_encrypt(plain_hex, key_hex, verbose=False):
    keys = generate_round_keys(hex_to_bits(key_hex))
    return bits_to_hex(des_block(hex_to_bits(plain_hex), keys, verbose))

def des_decrypt(cipher_hex, key_hex, verbose=False):
    keys = generate_round_keys(hex_to_bits(key_hex))
    return bits_to_hex(des_block(hex_to_bits(cipher_hex), keys[::-1], verbose))

# TẤN CÔNG VÉT CẠN DES RÚT GỌN
def key56_to_key64(key56):
    """Số 56 bit -> khóa 64 bit bằng cách chèn bit chẵn lẻ (parity lẻ) cho mỗi byte."""
    out = 0
    for i in range(8):
        seven = (key56 >> (49 - 7 * i)) & 0x7F
        parity = 1 - (bin(seven).count("1") % 2)
        out = (out << 8) | (seven << 1) | parity
    return out

def brute_force(plain_hex, cipher_hex, known_prefix, unknown_bits):
    """DES rút gọn: kẻ tấn công đã biết (56 - unknown_bits) bit đầu của khóa,
    thử toàn bộ 2^unknown_bits khả năng còn lại với cặp (bản rõ, bản mã) đã biết."""
    if not 0 < unknown_bits <= 24:
        raise ValueError("unknown_bits phải từ 1 đến 24 (vét cạn 56 bit không khả thi)")
    p_bits, target = hex_to_bits(plain_hex), hex_to_bits(cipher_hex)
    base = known_prefix << unknown_bits
    start = time.time()
    for guess in range(1 << unknown_bits):
        key64 = key56_to_key64(base | guess)
        keys = generate_round_keys(hex_to_bits(f"{key64:016X}"))
        if des_block(p_bits, keys) == target:
            return f"{key64:016X}", guess + 1, time.time() - start
    return None, 1 << unknown_bits, time.time() - start

# KIỂM THỬ
def demo():
    key, plain = "133457799BBCDFF1", "0123456789ABCDEF"
    print("=== 1. Khóa vòng (Key generation) ===")
    keys = generate_round_keys(hex_to_bits(key))
    print("Cipher key 56 bit:", bits_to_hex(permute(hex_to_bits(key), PC1)))
    for i in (1, 2, 16):
        print(f"  Round key {i:2} (48 bit) = {bits_to_hex(keys[i - 1])}")

    print("\n=== 2. Mã hóa / giải mã (vector chuẩn) ===")
    cipher = des_encrypt(plain, key)
    print("Bản rõ  :", plain)
    print("Khóa    :", key)
    print("Bản mã  :", cipher, "(mong đợi 85E813540F0AB405)")
    print("Giải mã :", des_decrypt(cipher, key))
    assert cipher == "85E813540F0AB405" and des_decrypt(cipher, key) == plain

    print("\n=== 3. Trường hợp báo lỗi ===")
    for label, args in (("Khóa thiếu ký tự", (plain, "1334")),
                        ("Bản rõ sai hex", ("ZZ3456789ABCDEF0", key))):
        try:
            des_encrypt(*args)
        except (ValueError, TypeError) as e:
            print(f"{label:<18} -> LỖI: {e}")

    print("\n=== 4. Hiệu ứng lan truyền (đổi 1 bit bản rõ) ===")
    c2 = des_encrypt("0123456789ABCDEE", key)
    diff = sum(a != b for a, b in zip(hex_to_bits(cipher), hex_to_bits(c2)))
    print(f"Bản mã mới {c2}: khác {diff}/64 bit")

    print("\n=== 5. Tấn công vét cạn DES rút gọn ===")
    # 56 bit dữ liệu của khóa = 7 bit đầu của mỗi byte (bỏ bit chẵn lẻ)
    key_int = int(key, 16)
    secret56 = 0
    for i in range(8):
        secret56 = (secret56 << 7) | (((key_int >> (56 - 8 * i)) & 0xFF) >> 1)
    for unknown in (12, 16):
        prefix = secret56 >> unknown
        found, tries, secs = brute_force(plain, cipher, prefix, unknown)
        ok = found is not None and des_encrypt(plain, found) == cipher
        print(f"Chưa biết {unknown} bit -> thử {tries:>7}/{1 << unknown} khóa, "
              f"{secs:6.2f}s, khôi phục khóa: {'ĐÚNG' if ok else 'SAI'}")
    print("Mỗi thêm 1 bit chưa biết thì thời gian tăng gấp đôi; vét cạn đủ 56 bit "
          "cần gấp 2^(56-16) lần mức 16 bit.")

def show_rounds():
    key, plain = "133457799BBCDFF1", "0123456789ABCDEF"
    print("Mã hóa từng vòng:")
    des_encrypt(plain, key, verbose=True)

def interactive():
    try:
        mode = input("Mã hóa (E) hay giải mã (D)? ").strip().upper()
        data = input("Dữ liệu 16 ký tự hex: ")
        key = input("Khóa 16 ký tự hex: ")
        if mode not in ("E", "D"):
            raise ValueError("Chỉ nhận E hoặc D")
        print("Kết quả:", (des_encrypt if mode == "E" else des_decrypt)(data, key))
    except (ValueError, TypeError, EOFError) as e:
        print("Dữ liệu không hợp lệ:", e)

if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    {"vong": show_rounds, "nhap": interactive}.get(arg, demo)()
