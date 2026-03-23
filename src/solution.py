import operator
import pandas as pd
import re

from typing import Callable

COLUMN_PATTERN = r"[A-Za-z_]+"
OPERATOR_PATTERN = r"[+\-*]" # +, -, *
ROLE_PATTERN = rf"\s*{COLUMN_PATTERN}(\s*{OPERATOR_PATTERN}\s*{COLUMN_PATTERN})*\s*"

OPERATOR_DICT: dict[str, Callable] = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
}


def _validate_new_column(new_column: str) -> bool:
    return bool(re.fullmatch(COLUMN_PATTERN, new_column))


def _validate_role(role_clean: str) -> bool:
    return bool(re.fullmatch(ROLE_PATTERN, role_clean))


def _extract_columns(role_clean: str) -> list[str]:
    return [col.strip() for col in re.split(OPERATOR_PATTERN, role_clean)]


def _extract_operators(role_clean: str) -> list[str]:
    return re.findall(OPERATOR_PATTERN, role_clean)


def _validate_columns_exist(columns: list[str], df: pd.DataFrame) -> bool:
    return all(col in df.columns for col in columns)


def add_virtual_column(
    df: pd.DataFrame, 
    role: str, 
    new_column: str
) -> pd.DataFrame:
    """
    Adds a new column to the DataFrame based on an arithmetic expression.

    Parameters:
    - df: pandas DataFrame
    - role: expression like "col1 + col2"
    - new_column: name of the new column

    Returns:
    - DataFrame with the new column, or empty DataFrame if validation fails
    """
    if not _validate_new_column(new_column):
        return pd.DataFrame([])
    
    role_clean: str = role.strip()

    if not _validate_role(role_clean):
        return pd.DataFrame([])
    
    columns: list[str] = _extract_columns(role_clean)
    operators: list[str] = _extract_operators(role_clean)

    if not _validate_columns_exist(columns, df):
        return pd.DataFrame([])
    
    try:
        result: pd.Series = df[columns[0]]

        for op, col in zip(operators, columns[1:]):
            result = OPERATOR_DICT[op](result, df[col])
            
    except Exception:
        return pd.DataFrame([])
    
    out: pd.DataFrame = df.copy()
    out[new_column] = result
    return out
