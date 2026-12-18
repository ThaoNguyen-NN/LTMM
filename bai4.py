from collections import Counter, defaultdict
import math
import re

# Bảng tần suất chữ cái tiếng Anh chuẩn (%)
ENGLISH_FREQ = {
    'A': 8.17,
    'B': 1.49,
    'C': 2.78,
    'D': 4.25,
    'E': 12.70,
    'F': 2.23,
    'G': 2.02,
    'H': 6.09,
    'I': 6.97,
    'J': 0.15,
    'K': 0.77,
    'L': 4.03,
    'M': 2.41,
    'N': 6.75,
    'O': 7.51,
    'P': 1.93,
    'Q': 0.10,
    'R': 5.99,
    'S': 6.33,
    'T': 9.06,
    'U': 2.76,
    'V': 0.98,
    'W': 2.36,
    'X': 0.15,
    'Y': 1.97,
    'Z': 0.07,
}


# Hàm toán học nền tảng
def extended_gcd(a: int, b: int):
  if a == 0:
    return b, 0, 1
  gcd_val, x1, y1 = extended_gcd(b % a, a)
  x = y1 - (b // a) * x1
  y = x1
  return gcd_val, x, y


def mod_inverse(a: int, m: int):
  gcd_val, x, _ = extended_gcd(a % m, m)
  if gcd_val != 1:
    return None
  return (x % m + m) % m


def chi_squared_score(text: str) -> float:
  n = len(text)
  if n == 0:
    return float('inf')
  counts = Counter(text)
  return sum(
      ((counts.get(char, 0) - n * (freq / 100.0)) ** 2) / (n * (freq / 100.0))
      for char, freq in ENGLISH_FREQ.items()
  )


# ==========================================
# 1. TẤN CÔNG MẬT MÃ CỘNG (SHIFT CIPHER)
# ==========================================
def encrypt_shift(plaintext: str, key: int) -> str:
  return ''.join(
      chr(((ord(c) - 65 + key) % 26) + 65)
      for c in plaintext.upper()
      if c.isalpha()
  )


def decrypt_shift(ciphertext: str, key: int) -> str:
  return ''.join(
      chr(((ord(c) - 65 - key) % 26) + 65) for c in ciphertext if c.isalpha()
  )


def attack_shift_frequency(ciphertext: str):
  clean_c = re.sub(r'[^A-Z]', '', ciphertext.upper())
  best_key, best_score, best_plain = 0, float('inf'), ''
  for k in range(26):
    candidate = decrypt_shift(clean_c, k)
    score = chi_squared_score(candidate)
    if score < best_score:
      best_score, best_key, best_plain = score, k, candidate
  return best_key, best_plain, best_score


# ==========================================
# 2. TẤN CÔNG MẬT MÃ AFFINE
# ==========================================
def decrypt_affine(ciphertext: str, k1: int, k2: int):
  k1_inv = mod_inverse(k1, 26)
  if k1_inv is None:
    return None
  return ''.join(
      chr(((k1_inv * ((ord(c) - 65) - k2)) % 26) + 65)
      for c in ciphertext
      if c.isalpha()
  )


def attack_affine_frequency(ciphertext: str):
  clean_c = re.sub(r'[^A-Z]', '', ciphertext.upper())
  top_cipher = [item[0] for item in Counter(clean_c).most_common(4)]
  best_pair, best_plain, best_score = None, '', float('inf')

  for i in range(len(top_cipher)):
    for j in range(len(top_cipher)):
      if i == j:
        continue
      c1, c2 = ord(top_cipher[i]) - 65, ord(top_cipher[j]) - 65
      for p1_char, p2_char in [('E', 'T'), ('E', 'A'), ('T', 'A')]:
        p1, p2 = ord(p1_char) - 65, ord(p2_char) - 65
        diff_p_inv = mod_inverse((p2 - p1) % 26, 26)
        if diff_p_inv is None:
          continue
        k1 = ((c2 - c1) * diff_p_inv) % 26
        k2 = (c1 - k1 * p1) % 26
        if math.gcd(k1, 26) == 1:
          plain = decrypt_affine(clean_c, k1, k2)
          score = chi_squared_score(plain)
          if score < best_score:
            best_score, best_pair, best_plain = score, (k1, k2), plain
  return best_pair, best_plain, best_score


# ==========================================
# 3. KIỂM ĐỊNH KASISKI CHO MẬT MÃ VIGENÈRE
# ==========================================
def encrypt_vigenere(plaintext: str, key: str) -> str:
  clean_p = re.sub(r'[^A-Z]', '', plaintext.upper())
  clean_k = re.sub(r'[^A-Z]', '', key.upper())
  return ''.join(
      chr(
          ((ord(clean_p[i]) - 65 + ord(clean_k[i % len(clean_k)]) - 65) % 26)
          + 65
      )
      for i in range(len(clean_p))
  )


def kasiski_examination(
    ciphertext: str, seq_len: int = 3, max_key_len: int = 15
):
  clean_c = re.sub(r'[^A-Z]', '', ciphertext.upper())
  positions = defaultdict(list)

  for i in range(len(clean_c) - seq_len + 1):
    sub = clean_c[i : i + seq_len]
    positions[sub].append(i)

  repeated_seqs = {k: v for k, v in positions.items() if len(v) > 1}
  distances = []
  for pos_list in repeated_seqs.values():
    for i in range(len(pos_list) - 1):
      distances.append(pos_list[i + 1] - pos_list[i])

  factor_counts = Counter()
  for dist in distances:
    for factor in range(2, min(dist + 1, max_key_len + 1)):
      if dist % factor == 0:
        factor_counts[factor] += 1

  return repeated_seqs, distances, factor_counts.most_common(5)


# --- KIỂM THỬ ĐẦY ĐỦ BÀI 4 ---
if __name__ == '__main__':
  # 1. Phá mã Cộng (K = 15)
  shift_plain = (
      'INFORMATIONSECURITYANDCRYPTOGRAPHYISAGREATFIELDTOSTUDYINFORMATIONSECURITY'
  )
  cipher_shift = encrypt_shift(shift_plain, 15)
  k_found, p_found, score = attack_shift_frequency(cipher_shift)
  print('=== 1. PHÁ MÃ CỘNG (THỐNG KÊ TẦN SUẤT) ===')
  print(f'Khóa tìm được: K = {k_found} (Chi-squared = {score:.2f})')
  print(f'Bản rõ       : {p_found[:60]}...\n')

  # 2. Phá mã Affine (K1 = 7, K2 = 8)
  sample_plain = (
      'THEQUICKBROWNFOXJUMPSOVERTHELAZYDOGINFORMATIONSECURITYISESSENTIAL'
  )
  cipher_affine = ''.join(
      chr(((7 * (ord(c) - 65) + 8) % 26) + 65) for c in sample_plain
  )
  pair, p_aff, score_aff = attack_affine_frequency(cipher_affine)
  print('=== 2. PHÁ MÃ AFFINE (GIẢI HỆ ĐỒNG DƯ) ===')
  print(f'Khóa tìm được: (k1, k2) = {pair} (Chi-squared = {score_aff:.2f})')
  print(f'Bản rõ       : {p_aff}\n')

  # 3. Kiểm định Kasiski (Vigenère, khóa độ dài 5: "CRYPT")
  vig_key = 'CRYPT'

  print('=== 3.1. KIỂM ĐỊNH KASISKI - TH1: BẢN MÃ ĐỦ DÀI (THÀNH CÔNG) ===')
  vig_plain_1 = 'CRYPTOGRAPHYISTHEPRACTICEANDSTUDYOFSECUREMESSAGESA' * 2
  vig_cipher_1 = encrypt_vigenere(vig_plain_1, vig_key)
  seqs_1, dists_1, top_1 = kasiski_examination(vig_cipher_1, seq_len=3)
  print(f'Các chuỗi lặp lại : {dict(list(seqs_1.items())[:3])}')
  print(f'Khoảng cách       : {dists_1[:6]}')
  print(f'Độ dài khóa dự đoán (Ước số phổ biến nhất): {top_1}\n')

  print('=== 3.2. KIỂM ĐỊNH KASISKI - TH2: BẢN MÃ QUÁ NGẮN (GIỚI HẠN) ===')
  vig_plain_2 = 'HELLOFRIEND'
  vig_cipher_2 = encrypt_vigenere(vig_plain_2, vig_key)
  seqs_2, dists_2, top_2 = kasiski_examination(vig_cipher_2, seq_len=3)
  print(f'Các chuỗi lặp lại : {seqs_2}')
  print(f'Khoảng cách       : {dists_2}')
  print(f'Độ dài khóa dự đoán (Ước số phổ biến nhất): {top_2}')
  if not seqs_2:
    print(
        '-> Thông báo: Không tìm thấy chuỗi lặp, không thể xác định độ dài'
        ' khóa!'
    )
