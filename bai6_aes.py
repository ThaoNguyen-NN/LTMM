"""
Bài 6: Mô phỏng AES (Advanced Encryption Standard) 

Không dùng bất kỳ thư viện mật mã nào. Chỉ dùng thư viện chuẩn của Python
(sys, argparse) cho phần giao diện dòng lệnh.

Thành phần:
  - Số học trường GF(2^8) với đa thức tối giản x^8 + x^4 + x^3 + x + 1 (0x11B)
  - Nghịch đảo trong GF(2^8) bằng thuật toán Euclid mở rộng trên đa thức
  - S-box / Inverse S-box sinh từ nghịch đảo + biến đổi affine
  - SubBytes, ShiftRows, MixColumns, AddRoundKey (và các phép nghịch đảo)
  - Key Expansion cho khóa 128 / 192 / 256 bit (Nr = 10 / 12 / 14)
  - Mã hóa / giải mã một khối 16 byte, và chế độ ECB với đệm PKCS#7

Quy ước state: mảng 16 byte theo thứ tự cột (column-major),
phần tử hàng r, cột c nằm ở chỉ số  r + 4*c  (đúng theo FIPS-197).
"""

import argparse
import sys

# ---------------------------------------------------------------------------
# 1. SỐ HỌC TRONG GF(2^8)
# ---------------------------------------------------------------------------
IRREDUCIBLE_POLY = 0x11B  # x^8 + x^4 + x^3 + x + 1
BLOCK_SIZE = 16           # AES luôn dùng khối 128 bit = 16 byte
VALID_KEY_SIZES = {16: 10, 24: 12, 32: 14}  # số byte khóa -> Nr


def gf_mul(a: int, b: int) -> int:
    """Nhân hai phần tử trong GF(2^8) (nhân kiểu 'Russian peasant')."""
    result = 0
    while b:
        if b & 1:
            result ^= a
        a <<= 1
        if a & 0x100:          # tràn bậc 8 -> rút gọn theo đa thức tối giản
            a ^= IRREDUCIBLE_POLY
        b >>= 1
    return result & 0xFF


def _deg(p: int) -> int:
    """Bậc của đa thức nhị phân p (p != 0)."""
    return p.bit_length() - 1


def _poly_divmod(a: int, b: int):
    """Chia đa thức trên GF(2): trả về (thương, dư)."""
    if b == 0:
        raise ZeroDivisionError("Chia cho đa thức 0")
    q, db = 0, _deg(b)
    while a and _deg(a) >= db:
        shift = _deg(a) - db
        q |= 1 << shift
        a ^= b << shift
    return q, a


def _poly_mul(a: int, b: int) -> int:
    """Nhân đa thức trên GF(2) (không rút gọn)."""
    result = 0
    while b:
        if b & 1:
            result ^= a
        a <<= 1
        b >>= 1
    return result


def gf_inverse(a: int) -> int:
    """
    Nghịch đảo nhân của a trong GF(2^8) bằng thuật toán Euclid mở rộng.
    Quy ước: nghịch đảo của 0 là 0 (theo đặc tả AES).
    Bất biến:  t_i * a  ≡  r_i  (mod m(x))
    """
    if not 0 <= a <= 0xFF:
        raise ValueError("Phần tử GF(2^8) phải nằm trong [0, 255]")
    if a == 0:
        return 0
    r0, r1 = IRREDUCIBLE_POLY, a
    t0, t1 = 0, 1
    while r1:
        q, r = _poly_divmod(r0, r1)
        r0, r1 = r1, r
        t0, t1 = t1, t0 ^ _poly_mul(q, t1)
    # Khi kết thúc r0 = gcd = 1, t0 là nghịch đảo
    return t0


# ---------------------------------------------------------------------------
# 2. SINH S-BOX VÀ INVERSE S-BOX
# ---------------------------------------------------------------------------
def _rotl8(x: int, n: int) -> int:
    """Xoay trái 8 bit."""
    return ((x << n) | (x >> (8 - n))) & 0xFF


def _build_sboxes():
    """S-box = biến đổi affine của nghịch đảo trong GF(2^8)."""
    sbox = [0] * 256
    inv_sbox = [0] * 256
    for x in range(256):
        b = gf_inverse(x)
        s = b ^ _rotl8(b, 1) ^ _rotl8(b, 2) ^ _rotl8(b, 3) ^ _rotl8(b, 4) ^ 0x63
        sbox[x] = s
        inv_sbox[s] = x
    return sbox, inv_sbox


SBOX, INV_SBOX = _build_sboxes()


# ---------------------------------------------------------------------------
# 3. BỐN PHÉP BIẾN ĐỔI TRONG MỖI VÒNG
# ---------------------------------------------------------------------------
def sub_bytes(state):
    """SubBytes: thay thế phi tuyến từng byte bằng S-box."""
    return [SBOX[b] for b in state]


def inv_sub_bytes(state):
    return [INV_SBOX[b] for b in state]


def shift_rows(state):
    """ShiftRows: hàng r được dịch vòng trái r byte."""
    out = [0] * 16
    for r in range(4):
        for c in range(4):
            out[r + 4 * c] = state[r + 4 * ((c + r) % 4)]
    return out


def inv_shift_rows(state):
    """Dịch vòng phải r byte cho hàng r."""
    out = [0] * 16
    for r in range(4):
        for c in range(4):
            out[r + 4 * ((c + r) % 4)] = state[r + 4 * c]
    return out


# Ma trận MixColumns và nghịch đảo của nó (hệ số trong GF(2^8))
_MIX = ((2, 3, 1, 1), (1, 2, 3, 1), (1, 1, 2, 3), (3, 1, 1, 2))
_INV_MIX = ((14, 11, 13, 9), (9, 14, 11, 13), (13, 9, 14, 11), (11, 13, 9, 14))


def _mix_with(state, matrix):
    out = [0] * 16
    for c in range(4):
        col = state[4 * c: 4 * c + 4]
        for r in range(4):
            v = 0
            for k in range(4):
                v ^= gf_mul(matrix[r][k], col[k])
            out[r + 4 * c] = v
    return out


def mix_columns(state):
    """MixColumns: nhân ma trận cố định với từng cột trong GF(2^8)."""
    return _mix_with(state, _MIX)


def inv_mix_columns(state):
    return _mix_with(state, _INV_MIX)


def add_round_key(state, round_key):
    """AddRoundKey: XOR state với khóa vòng (cả hai phải dài đúng 16 byte)."""
    if len(state) != BLOCK_SIZE:
        raise ValueError(
            f"State phải dài {BLOCK_SIZE} byte, nhận {len(state)}")
    if len(round_key) != BLOCK_SIZE:
        raise ValueError(
            f"Khóa vòng phải dài {BLOCK_SIZE} byte, nhận {len(round_key)}")
    return [s ^ k for s, k in zip(state, round_key)]


# ---------------------------------------------------------------------------
# 4. KEY EXPANSION
# ---------------------------------------------------------------------------
def key_expansion(key: bytes):
    """
    Sinh (Nr + 1) khóa vòng, mỗi khóa 16 byte: K0, K1, ..., KNr.
    Nk = số word của khóa (4/6/8), Nr = Nk + 6.
    """
    if not isinstance(key, (bytes, bytearray)):
        raise TypeError("Khóa phải là kiểu bytes")
    if len(key) not in VALID_KEY_SIZES:
        raise ValueError(
            f"Độ dài khóa không hợp lệ: {len(key)} byte (cần 16, 24 hoặc 32)")
    nk = len(key) // 4
    nr = VALID_KEY_SIZES[len(key)]

    words = [list(key[4 * i: 4 * i + 4]) for i in range(nk)]
    rcon = 1
    for i in range(nk, 4 * (nr + 1)):
        temp = list(words[i - 1])
        if i % nk == 0:
            temp = temp[1:] + temp[:1]               # RotWord
            temp = [SBOX[b] for b in temp]           # SubWord
            temp[0] ^= rcon                          # XOR hằng số vòng
            rcon = gf_mul(rcon, 2)
        elif nk > 6 and i % nk == 4:                 # chỉ với khóa 256 bit
            temp = [SBOX[b] for b in temp]
        words.append([w ^ t for w, t in zip(words[i - nk], temp)])

    round_keys = []
    for r in range(nr + 1):
        rk = []
        for w in words[4 * r: 4 * r + 4]:
            rk.extend(w)
        round_keys.append(rk)
    return round_keys


# ---------------------------------------------------------------------------
# 5. MÃ HÓA / GIẢI MÃ MỘT KHỐI
# ---------------------------------------------------------------------------
def _check_block(block: bytes):
    if not isinstance(block, (bytes, bytearray)):
        raise TypeError("Khối dữ liệu phải là kiểu bytes")
    if len(block) != BLOCK_SIZE:
        raise ValueError(f"Khối phải dài đúng {BLOCK_SIZE} byte, nhận {len(block)}")


def _check_round_keys(round_keys):
    """
    Kiểm tra cấu trúc Round Keys: danh sách (Nr + 1) khóa vòng với
    Nr thuộc {10, 12, 14}; mỗi khóa vòng gồm đúng 16 số nguyên trong [0, 255].
    """
    if not isinstance(round_keys, (list, tuple)):
        raise TypeError("Round keys phải là list hoặc tuple các khóa vòng")
    valid_counts = sorted(nr + 1 for nr in VALID_KEY_SIZES.values())
    if len(round_keys) not in valid_counts:
        raise ValueError(
            f"Số khóa vòng không hợp lệ: {len(round_keys)} "
            f"(cần một trong {valid_counts})")
    for i, rk in enumerate(round_keys):
        if not isinstance(rk, (list, tuple, bytes, bytearray)):
            raise TypeError(f"Khóa vòng K{i} phải là dãy byte")
        if len(rk) != BLOCK_SIZE:
            raise ValueError(
                f"Khóa vòng K{i} phải dài {BLOCK_SIZE} byte, nhận {len(rk)}")
        if any((not isinstance(b, int)) or not 0 <= b <= 0xFF for b in rk):
            raise ValueError(f"Khóa vòng K{i} chứa giá trị ngoài [0, 255]")


def _log(verbose: bool, label: str, data):
    """In một dòng trạng thái (hex) khi bật chế độ verbose."""
    if verbose:
        print(f"  {label:<14}{bytes(data).hex()}")


def encrypt_block(block: bytes, round_keys, verbose: bool = False) -> bytes:
    """
    Pre-round (K0) -> Nr-1 vòng đầy đủ -> vòng cuối (không MixColumns).
    verbose=True: in state sau từng phép biến đổi của từng vòng
    (cùng định dạng với Appendix B/C của FIPS-197).
    """
    _check_block(block)
    _check_round_keys(round_keys)
    nr = len(round_keys) - 1
    if verbose:
        print(f"Plaintext: {bytes(block).hex()}   (Nr = {nr})")
        print("Round 0 (pre-round):")
        _log(True, "input", block)
        _log(True, "round key K0", round_keys[0])
    state = add_round_key(list(block), round_keys[0])      # pre-round
    _log(verbose, "AddRoundKey", state)

    for r in range(1, nr):
        if verbose:
            print(f"Round {r}:")
            _log(True, "start", state)
        state = sub_bytes(state)
        _log(verbose, "SubBytes", state)
        state = shift_rows(state)
        _log(verbose, "ShiftRows", state)
        state = mix_columns(state)
        _log(verbose, "MixColumns", state)
        _log(verbose, f"round key K{r}", round_keys[r])
        state = add_round_key(state, round_keys[r])
        _log(verbose, "AddRoundKey", state)

    if verbose:
        print(f"Round {nr} (vòng cuối, không có MixColumns):")
        _log(True, "start", state)
    state = sub_bytes(state)                               # vòng cuối
    _log(verbose, "SubBytes", state)
    state = shift_rows(state)
    _log(verbose, "ShiftRows", state)
    _log(verbose, f"round key K{nr}", round_keys[nr])
    state = add_round_key(state, round_keys[nr])
    _log(verbose, "AddRoundKey", state)
    if verbose:
        print(f"Ciphertext: {bytes(state).hex()}")
    return bytes(state)


def decrypt_block(block: bytes, round_keys, verbose: bool = False) -> bytes:
    """
    Giải mã: đảo ngược từng vòng của mã hóa, từ Round Nr xuống Round 1,
    rồi đảo Pre-round (K0). Vòng được đánh số theo khóa vòng, giống sơ đồ
    AES (Figure 7.1): "Round r" ở đây là phép ĐẢO của "Round r" khi mã hóa.

      Mã hóa Round r (r < Nr): SubBytes, ShiftRows, MixColumns, AddRoundKey(Kr)
      Giải mã Round r        : AddRoundKey(Kr), InvMixColumns, InvShiftRows, InvSubBytes
      Round Nr (vòng cuối)   : không có MixColumns / InvMixColumns

    Nhờ vậy, state sau khi đảo Round r chính là state đầu vào (start) của
    Round r khi mã hóa, dễ đối chiếu từng bước với chế độ verbose của mã hóa.
    """
    _check_block(block)
    _check_round_keys(round_keys)
    nr = len(round_keys) - 1
    state = list(block)
    if verbose:
        print(f"Ciphertext: {bytes(block).hex()}   (Nr = {nr})")

    for r in range(nr, 0, -1):
        if verbose:
            note = ", vòng cuối, không có InvMixColumns" if r == nr else ""
            print(f"Round {r} (đảo ngược Round {r} khi mã hóa{note}):")
            _log(True, "start", state)
            _log(True, f"round key K{r}", round_keys[r])
        state = add_round_key(state, round_keys[r])
        _log(verbose, "AddRoundKey", state)
        if r != nr:
            state = inv_mix_columns(state)
            _log(verbose, "InvMixColumns", state)
        state = inv_shift_rows(state)
        _log(verbose, "InvShiftRows", state)
        state = inv_sub_bytes(state)
        _log(verbose, "InvSubBytes", state)

    if verbose:
        print("Round 0 (đảo ngược Pre-round khi mã hóa):")
        _log(True, "start", state)
        _log(True, "round key K0", round_keys[0])
    state = add_round_key(state, round_keys[0])
    _log(verbose, "AddRoundKey", state)
    if verbose:
        print(f"Plaintext: {bytes(state).hex()}")
    return bytes(state)


# ---------------------------------------------------------------------------
# 6. CHẾ ĐỘ ECB + ĐỆM PKCS#7 (để mã hóa dữ liệu độ dài bất kỳ)
# ---------------------------------------------------------------------------
def pkcs7_pad(data: bytes) -> bytes:
    n = BLOCK_SIZE - len(data) % BLOCK_SIZE
    return data + bytes([n]) * n


def pkcs7_unpad(data: bytes) -> bytes:
    if not data or len(data) % BLOCK_SIZE != 0:
        raise ValueError("Dữ liệu đệm không hợp lệ (độ dài sai)")
    n = data[-1]
    if not 1 <= n <= BLOCK_SIZE or data[-n:] != bytes([n]) * n:
        raise ValueError("Đệm PKCS#7 không hợp lệ (sai khóa hoặc dữ liệu hỏng)")
    return data[:-n]


def encrypt_ecb(plaintext: bytes, key: bytes) -> bytes:
    rks = key_expansion(key)
    data = pkcs7_pad(plaintext)
    return b"".join(encrypt_block(data[i:i + 16], rks)
                    for i in range(0, len(data), 16))


def decrypt_ecb(ciphertext: bytes, key: bytes) -> bytes:
    if len(ciphertext) == 0 or len(ciphertext) % BLOCK_SIZE:
        raise ValueError("Bản mã phải có độ dài là bội số của 16 byte")
    rks = key_expansion(key)
    data = b"".join(decrypt_block(ciphertext[i:i + 16], rks)
                    for i in range(0, len(ciphertext), 16))
    return pkcs7_unpad(data)


# ---------------------------------------------------------------------------
# 7. KIỂM THỬ VỚI VECTOR CHUẨN FIPS-197 (Appendix C)
# ---------------------------------------------------------------------------
def self_test() -> bool:
    plaintext = bytes.fromhex("00112233445566778899aabbccddeeff")
    vectors = [
        ("AES-128", "000102030405060708090a0b0c0d0e0f",
         "69c4e0d86a7b0430d8cdb78070b4c55a"),
        ("AES-192", "000102030405060708090a0b0c0d0e0f1011121314151617",
         "dda97ca4864cdfe06eaf70a0ec0d7191"),
        ("AES-256",
         "000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f",
         "8ea2b7ca516745bfeafc49904b496089"),
    ]
    ok = True
    # Kiểm tra vài giá trị S-box đã biết
    assert SBOX[0x00] == 0x63 and SBOX[0x53] == 0xED and SBOX[0xFF] == 0x16
    for name, key_hex, ct_hex in vectors:
        rks = key_expansion(bytes.fromhex(key_hex))
        ct = encrypt_block(plaintext, rks)
        pt = decrypt_block(ct, rks)
        good = ct.hex() == ct_hex and pt == plaintext
        ok &= good
        print(f"[{'OK' if good else 'FAIL'}] {name}: {ct.hex()}")
    # Kiểm tra ECB với dữ liệu độ dài bất kỳ
    msg = "Xin chào AES - Bách khoa Hà Nội".encode("utf-8")
    key = bytes(range(16))
    good = decrypt_ecb(encrypt_ecb(msg, key), key) == msg
    ok &= good
    print(f"[{'OK' if good else 'FAIL'}] ECB + PKCS#7 khứ hồi")

    # Kiểm tra các đầu vào sai phải bị từ chối
    rks = key_expansion(bytes(range(16)))
    block = bytes(16)
    bad_cases = {
        "add_round_key: state sai độ dài": lambda: add_round_key([0] * 15, rks[0]),
        "add_round_key: khóa vòng sai độ dài": lambda: add_round_key([0] * 16, [0] * 8),
        "round keys: sai số lượng": lambda: encrypt_block(block, rks[:5]),
        "round keys: một khóa vòng thiếu byte": lambda: encrypt_block(
            block, rks[:1] + [rks[1][:15]] + rks[2:]),
        "round keys: giá trị ngoài [0,255]": lambda: decrypt_block(
            block, rks[:1] + [[256] + rks[1][1:]] + rks[2:]),
        "round keys: sai kiểu": lambda: encrypt_block(block, "abc"),
    }
    for name, call in bad_cases.items():
        try:
            call()
            good = False
        except (ValueError, TypeError):
            good = True
        ok &= good
        print(f"[{'OK' if good else 'FAIL'}] Từ chối đầu vào sai - {name}")
    return ok


def _parse_hex(label: str, text: str) -> bytes:
    try:
        return bytes.fromhex(text)
    except ValueError:
        raise ValueError(f"{label} phải là chuỗi hex hợp lệ")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="AES tự cài đặt (128/192/256 bit)")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("test", help="chạy kiểm thử với vector FIPS-197")
    for name in ("enc", "dec", "trace", "dtrace"):
        s = sub.add_parser(
            name, help="enc/dec: mã hóa/giải mã MỘT khối 16 byte (hex); "
                       "trace/dtrace: mã hóa/giải mã và in chi tiết từng vòng")
        s.add_argument("key", help="khóa hex (32/48/64 ký tự)")
        s.add_argument("block", help="khối dữ liệu hex (32 ký tự)")
    args = p.parse_args(argv)

    try:
        if args.cmd in (None, "test"):
            return 0 if self_test() else 1
        key = _parse_hex("Khóa", args.key)
        block = _parse_hex("Khối dữ liệu", args.block)
        rks = key_expansion(key)
        if args.cmd == "trace":
            encrypt_block(block, rks, verbose=True)
        elif args.cmd == "dtrace":
            decrypt_block(block, rks, verbose=True)
        else:
            fn = encrypt_block if args.cmd == "enc" else decrypt_block
            print(fn(block, rks).hex())
        return 0
    except (ValueError, TypeError) as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
