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


# Hàm toán học nền tảng (tự cài đặt không dùng thư viện ngoài)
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
  """Tính điểm Chi-squared: điểm càng thấp, văn bản càng giống tiếng Anh."""
  n = len(text)
  if n == 0:
    return float('inf')
  counts = Counter(text)
  score = 0.0
  for char, freq in ENGLISH_FREQ.items():
    observed = counts.get(char, 0)
    expected = n * (freq / 100.0)
    score += ((observed - expected) ** 2) / expected
  return score


# ==========================================
# 1. TẤN CÔNG MẬT MÃ CỘNG (SHIFT CIPHER)
# ==========================================
def decrypt_shift(ciphertext: str, key: int) -> str:
  return ''.join(
      chr(((ord(c) - 65 - key) % 26) + 65) for c in ciphertext if c.isalpha()
  )


def attack_shift_frequency(ciphertext: str):
  """Giải mã tự động mật mã Cộng bằng tối ưu hóa Chi-squared."""
  clean_c = re.sub(r'[^A-Z]', '', ciphertext.upper())
  best_key = 0
  best_score = float('inf')
  best_plain = ''

  for k in range(26):
    candidate = decrypt_shift(clean_c, k)
    score = chi_squared_score(candidate)
    if score < best_score:
      best_score = score
      best_key = k
      best_plain = candidate
  return best_key, best_plain, best_score


def brute_force_shift(ciphertext: str):
  """Vét cạn toàn bộ 25 khóa dịch chuyển (k = 1..25)."""
  clean_c = re.sub(r'[^A-Z]', '', ciphertext.upper())
  results = []
  for k in range(1, 26):
    results.append((k, decrypt_shift(clean_c, k)))
  return results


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
  """Giải hệ phương trình đồng dư từ 2 chữ cái tần suất cao nhất."""
  clean_c = re.sub(r'[^A-Z]', '', ciphertext.upper())
  top_cipher = [item[0] for item in Counter(clean_c).most_common(4)]
  top_english = ['E', 'T', 'A', 'O']  # E=4, T=19, A=0, O=14

  best_pair = None
  best_plain = ''
  best_score = float('inf')

  # Thử ghép cặp 2 chữ cái phổ biến nhất bản mã với các cặp chữ cái tiếng Anh
  for i in range(len(top_cipher)):
    for j in range(len(top_cipher)):
      if i == j:
        continue
      c1 = ord(top_cipher[i]) - 65
      c2 = ord(top_cipher[j]) - 65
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
            best_score = score
            best_pair = (k1, k2)
            best_plain = plain

  return best_pair, best_plain, best_score


def brute_force_affine(ciphertext: str):
  """Vét cạn toàn bộ 312 khóa Affine (12 giá trị k1 khả nghịch * 26 giá trị k2)."""
  clean_c = re.sub(r'[^A-Z]', '', ciphertext.upper())
  valid_k1 = [k for k in range(1, 26) if math.gcd(k, 26) == 1]  # 12 giá trị
  candidates = []
  for k1 in valid_k1:
    for k2 in range(26):
      plain = decrypt_affine(clean_c, k1, k2)
      score = chi_squared_score(plain)
      candidates.append((score, k1, k2, plain))

  candidates.sort(key=lambda x: x[0])
  return candidates  # Trả về danh sách đã xếp hạng theo độ giống tiếng Anh


# ==========================================
# 3. KIỂM ĐỊNH KASISKI CHO MẬT MÃ VIGENÈRE
# ==========================================
def kasiski_examination(
    ciphertext: str, seq_len: int = 3, max_key_len: int = 15
):
  """Tìm các chuỗi lặp lại để ước lượng độ dài khóa Vigenere."""
  clean_c = re.sub(r'[^A-Z]', '', ciphertext.upper())
  positions = defaultdict(list)

  # Tìm vị trí xuất hiện của mọi chuỗi con độ dài seq_len
  for i in range(len(clean_c) - seq_len + 1):
    sub = clean_c[i : i + seq_len]
    positions[sub].append(i)

  repeated_seqs = {k: v for k, v in positions.items() if len(v) > 1}
  distances = []
  for seq, pos_list in repeated_seqs.items():
    for i in range(len(pos_list) - 1):
      distances.append(pos_list[i + 1] - pos_list[i])

  # Đếm tần suất các ước số của khoảng cách
  factor_counts = Counter()
  for dist in distances:
    for factor in range(2, min(dist + 1, max_key_len + 1)):
      if dist % factor == 0:
        factor_counts[factor] += 1

  return repeated_seqs, distances, factor_counts.most_common(5)


# --- KIỂM THỬ BÀI 4 ---
if __name__ == '__main__':
  # 1. Test tấn công mật mã Cộng (Bản rõ mã hóa với K = 15)
  cipher_shift = (
      'XCUDBBPIDXDCITRJCXINPCSRGNEIDVGPEWNXHPXVGTPIUXTASI'
      'DHIJSDXCUDBBPIDXDCITRJCXIN'
  )
  k_found, p_found, score = attack_shift_frequency(cipher_shift)
  print(f'=== 1. PHÁ MÃ CỘNG (THỐNG KÊ TẦN SUẤT) ===')
  print(f'Khóa tìm được: K = {k_found} (Chi-squared = {score:.2f})')
  print(f'Bản rõ       : {p_found[:60]}...\n')

  # 2. Test tấn công mật mã Affine (Bản rõ mã hóa với K1 = 7, K2 = 8)
  sample_plain = (
      'THEQUICKBROWNFOXJUMPSOVERTHELAZYDOGINFORMATIONSECURITYISESSENTIAL'
  )
  cipher_affine = ''.join(
      chr(((7 * (ord(c) - 65) + 8) % 26) + 65) for c in sample_plain
  )
  pair, p_aff, score_aff = attack_affine_frequency(cipher_affine)
  print(f'=== 2. PHÁ MÃ AFFINE (GIẢI HỆ ĐỒNG DƯ) ===')
  print(f'Khóa tìm được: (k1, k2) = {pair} (Chi-squared = {score_aff:.2f})')
  print(f'Bản rõ       : {p_aff}\n')

  # 3. Test Kasiski cho Vigenere (Mã hóa với khóa độ dài 5: "CRYPT")
  vig_plain = (
      'CRYPTOGRAPHYISTHEPRACTICEANDSTUDYOFTECHNIQUESFORSECURECOMMUNICATION'
      'CRYPTOGRAPHYISTHEPRACTICE'
  )
  vig_key = 'CRYPT'
  vig_cipher = ''.join(
      chr(
          ((ord(vig_plain[i]) - 65 + ord(vig_key[i % len(vig_key)]) - 65) % 26)
          + 65
      )
      for i in range(len(vig_plain))
  )
  seqs, dists, top_lengths = kasiski_examination(vig_cipher, seq_len=4)
  print(f'=== 3. KIỂM ĐỊNH KASISKI (VIGENÈRE) ===')
  print(f'Các chuỗi lặp lại : {dict(list(seqs.items())[:3])}')
  print(f'Khoảng cách       : {dists[:6]}')
  print(f'Độ dài khóa dự đoán (Ước số phổ biến nhất): {top_lengths}')
