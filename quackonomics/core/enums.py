from enum import StrEnum

TransactionCategory = StrEnum(
    "TransactionCategory",
    [
        "groceries",
        "entertainment",
    ],
)

TransactionSource = StrEnum(
    "TransactionSource",
    [
        "manual",
        "recurring",
        "planned",
    ],
)

AccountKind = StrEnum(
    "AccountKind",
    [
        "checking",
        "savings",
        "cash",
    ],
)
