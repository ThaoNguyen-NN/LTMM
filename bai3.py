import math
import re


def clean_text(text: str) -> str:
  """Chuẩn hóa văn bản: chỉ giữ lại chữ cái và chuyển thành in hoa."""
  return re.sub(r'[^A-Za-z]', '', text).upper()


# ==========================================
# 1. MẬT MÃ CHUYỂN VỊ HÀNG RÀO (RAIL FENCE)
# ==========================================
def rail_fence_encrypt(plaintext: str, rails: int) -> str:
  if rails <= 1:
    return clean_text(plaintext)
  text = clean_text(plaintext)
  fence = [[] for _ in range(rails)]
  row, step = 0, 1

  for char in text:
    fence[row].append(char)
    if row == 0:
      step = 1
    elif row == rails - 1:
      step = -1
    row += step

  return ''.join(''.join(r) for r in fence)


def rail_fence_decrypt(ciphertext: str, rails: int) -> str:
  if rails <= 1:
    return ciphertext
  n = len(ciphertext)
  # Đánh dấu đường đi zigzag
  matrix = [['' for _ in range(n)] for _ in range(rails)]
  row, step = 0, 1
  for col in range(n):
    matrix[row][col] = '*'
    if row == 0:
      step = 1
    elif row == rails - 1:
      step = -1
    row += step

  # Điền bản mã theo từng hàng
  idx = 0
  for r in range(rails):
    for c in range(n):
      if matrix[r][c] == '*' and idx < n:
        matrix[r][c] = ciphertext[idx]
        idx += 1

  # Đọc lại theo đường zigzag
  result = []
  row, step = 0, 1
  for col in range(n):
    result.append(matrix[row][col])
    if row == 0:
      step = 1
    elif row == rails - 1:
      step = -1
    row += step

  return ''.join(result)


# ==========================================
# 2. CHUYỂN VỊ CỘT CÓ KHÓA (COLUMNAR)
# ==========================================
def validate_and_invert_key(key: tuple) -> tuple:
  """Kiểm tra tính hợp lệ của hoán vị (1..n) và trả về khóa nghịch đảo."""
  n = len(key)
  if sorted(key) != list(range(1, n + 1)):
    raise ValueError(
        f'Khóa {key} không hợp lệ! Phải là một hoán vị của (1..{n}).'
    )

  inv_key = [0] * n
  for idx, val in enumerate(key):
    inv_key[val - 1] = idx + 1
  return tuple(inv_key)


def columnar_encrypt(plaintext: str, key: tuple, pad_char: str = 'X') -> str:
  validate_and_invert_key(key)
  text = clean_text(plaintext)
  cols = len(key)
  rows = math.ceil(len(text) / cols)

  # Bù ký tự padding cho đủ ma trận
  padded_text = text.ljust(rows * cols, pad_char)
  matrix = [
      list(padded_text[i * cols : (i + 1) * cols]) for i in range(rows)
  ]

  # Đọc cột theo thứ tự nhãn khóa 1 -> cols
  ciphertext = []
  for order in range(1, cols + 1):
    col_idx = key.index(order)
    for r in range(rows):
      ciphertext.append(matrix[r][col_idx])

  return ''.join(ciphertext)


def columnar_decrypt(ciphertext: str, key: tuple) -> str:
  inv_key = validate_and_invert_key(key)
  cols = len(key)
  if len(ciphertext) % cols != 0:
    raise ValueError('Độ dài bản mã không chia hết cho kích thước khóa!')

  rows = len(ciphertext) // cols
  matrix = [['' for _ in range(cols)] for _ in range(rows)]

  # Phân bổ từng đoạn bản mã về đúng cột gốc nhờ khóa nghịch đảo
  idx = 0
  for order in range(1, cols + 1):
    original_col = inv_key[order - 1] - 1
    for r in range(rows):
      matrix[r][original_col] = ciphertext[idx]
      idx += 1

  return ''.join(''.join(row) for row in matrix)


# ==========================================
# 3. CHUYỂN VỊ KÉP (DOUBLE TRANSPOSITION)
# ==========================================
def double_transposition_encrypt(
    plaintext: str, key1: tuple, key2: tuple
) -> str:
  stage1 = columnar_encrypt(plaintext, key1)
  return columnar_encrypt(stage1, key2)


def double_transposition_decrypt(
    ciphertext: str, key1: tuple, key2: tuple
) -> str:
  stage1 = columnar_decrypt(ciphertext, key2)
  return columnar_decrypt(stage1, key1)


# --- KIỂM THỬ BÀI 3 ---
if __name__ == '__main__':
  sample_text = 'INFORMATION SECURITY AND CRYPTOGRAPHY'
  K_std = (3, 2, 6, 1, 5, 4)

  print('=== 1. RAIL FENCE (Rails = 3) ===')
  rf_enc = rail_fence_encrypt(sample_text, 3)
  print(f'Bản mã : {rf_enc}')
  print(f'Giải mã: {rail_fence_decrypt(rf_enc, 3)}\n')

  print('=== 2. COLUMNAR TRANSPOSITION ===')
  print(
      f'Khóa K = {K_std} -> Khóa nghịch đảo K^-1 ='
      f' {validate_and_invert_key(K_std)}'
  )
  col_enc = columnar_encrypt(sample_text, K_std)
  print(f'Bản mã : {col_enc}')
  print(f'Giải mã: {columnar_decrypt(col_enc, K_std)}\n')

  print('=== 3. DOUBLE TRANSPOSITION ===')
  dbl_enc = double_transposition_encrypt(sample_text, K_std, K_std)
  print(f'Bản mã : {dbl_enc}')
  print(f'Giải mã: {double_transposition_decrypt(dbl_enc, K_std, K_std)}')
