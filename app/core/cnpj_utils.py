"""
Utilitários para CNPJ/CPF compatíveis com o formato alfanumérico
introduzido pela Receita Federal a partir de julho de 2026.

Formatos aceitos:
  - Numérico (atual): 14 dígitos [0-9]{14}
  - Alfanumérico (novo): [A-Z0-9]{12}[0-9]{2}
    Letras permitidas: A-Z exceto I, O, Q, F (conforme RFB IN 2.229/2024)

Referências:
  - Instrução Normativa RFB nº 2.119/2022
  - IN 2.229/2024
"""
import re

# Letras proibidas no CNPJ alfanumérico pela RFB
_FORBIDDEN_LETTERS = re.compile(r"[IOQF]")

# Padrão CNPJ alfanumérico: 12 posições alfanuméricas (sem I,O,Q,F) + 2 dígitos
_PATTERN_ALPHANUMERIC = re.compile(r"^[A-HJ-NPR-Z0-9]{12}[0-9]{2}$")

# Padrão CNPJ numérico atual
_PATTERN_NUMERIC = re.compile(r"^[0-9]{14}$")


def normalize_cnpj(value: str) -> str:
    """
    Remove a máscara de CNPJ/CPF, mantendo caracteres alfanuméricos em maiúsculo.

    Exemplos:
      "12.345.678/0001-99"  → "12345678000199"
      "1A.B2C.DEF/0001-99" → "1AB2CDEF000199"
    """
    return re.sub(r"[\s.\\/\-]", "", str(value or "").upper().strip())


def is_valid_cnpj_format(value: str) -> bool:
    """
    Valida o formato de CNPJ (numérico ou alfanumérico).
    Não valida os dígitos verificadores.
    """
    normalized = normalize_cnpj(value)
    if len(normalized) != 14:
        return False
    return bool(_PATTERN_NUMERIC.match(normalized) or _PATTERN_ALPHANUMERIC.match(normalized))


def format_cnpj_display(value: str) -> str:
    """
    Formata CNPJ para exibição: XX.XXX.XXX/XXXX-XX

    Exemplos:
      "12345678000199"  → "12.345.678/0001-99"
      "1AB2CDEF000199" → "1A.B2C.DEF/0001-99"
    """
    n = normalize_cnpj(value)
    if len(n) != 14:
        return value
    return f"{n[0:2]}.{n[2:5]}.{n[5:8]}/{n[8:12]}-{n[12:14]}"
