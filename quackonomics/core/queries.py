import datetime
from dataclasses import dataclass
from uuid import UUID, uuid4

from quackonomics.core.enums import AccountKind, TransactionCategory, TransactionSource


@dataclass
class Query:
    query: str
    parameters: list | None = None


def create_table_transactions() -> Query:
    query = """
    CREATE TABLE IF NOT EXISTS transactions (
        id UUID PRIMARY KEY,
        date DATE NOT NULL,
        amount DOUBLE NOT NULL,
        description TEXT NOT NULL,
        account TEXT NOT NULL,
        category TEXT NOT NULL,
        source TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """

    return Query(query=query)


def create_table_recurrent_expenses() -> Query:
    query = """
    CREATE TABLE IF NOT EXISTS recurrent_expenses (
        id UUID PRIMARY KEY,
        amount DOUBLE NOT NULL,
        description TEXT NOT NULL,
        account TEXT NOT NULL,
        category TEXT NOT NULL,
        last_generated DATE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """

    return Query(query=query)


def create_table_planned_expenses() -> Query:
    query = """
    CREATE TABLE IF NOT EXISTS planned_expenses (
        id UUID PRIMARY KEY,
        due_date DATE NOT NULL,
        expected_amount DOUBLE NOT NULL,
        description TEXT NOT NULL,
        account TEXT NOT NULL,
        category TEXT NOT NULL,
        is_due BOOLEAN DEFAULT FALSE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """

    return Query(query=query)


def create_table_accounts() -> Query:
    query = """
    CREATE TABLE IF NOT EXISTS accounts (
        name TEXT PRIMARY KEY,
        kind TEXT NOT NULL
    )
    """

    return Query(query=query)


def add_transaction(
    date: datetime.date,
    amount: float,
    description: str,
    account: str,
    category: TransactionCategory,
    source: TransactionSource,
) -> Query:
    query = """
    INSERT INTO transactions
    (id, date, amount, description, account, category, source)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    parameters = [uuid4(), date, amount, description, account, category, source]

    return Query(query=query, parameters=parameters)


def add_planned_expense(
    due_date: datetime.date,
    expected_amount: float,
    description: str,
    account: str,
    category: TransactionCategory,
) -> Query:
    query = """
    INSERT INTO planned_expenses
    (id, due_date, expected_amount, description, account, category)
    VALUES (?, ?, ?, ?, ?, ?)
    """
    parameters = [uuid4(), due_date, expected_amount, description, account, category]

    return Query(query=query, parameters=parameters)


def add_recurrent_expense(
    amount: float, description: str, account: str, category: TransactionCategory
) -> Query:
    query = """
    INSERT INTO recurrent_expenses
    (id, amount, description, account, category)
    VALUES (?, ?, ?, ?, ?)
    """
    parameters = [uuid4(), amount, description, account, category]

    return Query(query=query, parameters=parameters)


def add_account(name: str, kind: AccountKind) -> Query:
    query = """
    INSERT INTO accounts
    (name, kind)
    VALUES (?, ?)
    """
    parameters = [name, kind]

    return Query(query=query, parameters=parameters)


def edit_transaction(
    id: UUID,
    date: datetime.date,
    amount: float,
    description: str,
    account: str,
    category: TransactionCategory,
    source: TransactionSource,
) -> Query:
    query = """
    UPDATE transactions
    SET
        date = ?,
        amount = ?,
        description = ?,
        account = ?,
        category = ?,
        source = ?
    WHERE id = ?
    """
    parameters = [date, amount, description, account, category, source, id]

    return Query(query=query, parameters=parameters)


def edit_planned_expense(
    id: UUID,
    due_date: datetime.date,
    expected_amount: float,
    description: str,
    account: str,
    category: TransactionCategory,
) -> Query:
    query = """
    UPDATE planned_expenses
    SET
        due_date = ?,
        expected_amount = ?,
        description = ?,
        account = ?,
        category = ?
    WHERE id = ?
    """
    parameters = [due_date, expected_amount, description, account, category, id]

    return Query(query=query, parameters=parameters)


def edit_recurrent_expense(
    id: UUID,
    amount: float,
    description: str,
    account: str,
    category: TransactionCategory,
) -> Query:
    query = """
    UPDATE recurrent_expenses
    SET
        amount = ?,
        description = ?,
        account = ?,
        category = ?
    WHERE id = ?
    """
    parameters = [amount, description, account, category, id]

    return Query(query=query, parameters=parameters)


def delete_transaction(id: UUID) -> Query:
    query = """
    DELETE FROM transactions
    WHERE id = ?
    """
    parameters = [id]

    return Query(query=query, parameters=parameters)


def delete_planned_expense(id: UUID) -> Query:
    query = """
    DELETE FROM planned_expenses
    WHERE id = ?
    """
    parameters = [id]

    return Query(query=query, parameters=parameters)


def delete_recurrent_expense(id: UUID) -> Query:
    query = """
    DELETE FROM recurrent_expenses
    WHERE id = ?
    """
    parameters = [id]

    return Query(query=query, parameters=parameters)


def get_transactions_between(start: datetime.date, end: datetime.date) -> Query:
    query = """
    SELECT id, date, amount, description, account, category, source
    FROM transactions
    WHERE date >= ? AND date <= ?
    ORDER BY date ASC
    """
    parameters = [start, end]

    return Query(query=query, parameters=parameters)


def get_monthly_totals() -> Query:
    query = """
    SELECT strftime('%Y-%m', date) AS month,
        SUM(amount) AS total
    FROM transactions
    GROUP BY month
    ORDER BY month
    """

    return Query(query=query)


def get_category_breakdown() -> Query:
    query = """
    SELECT category, SUM(amount) AS total
    FROM transactions
    WHERE amount < 0
    GROUP BY category
    ORDER BY total ASC
    """

    return Query(query=query)


def get_accounts() -> Query:
    query = """
    SELECT name
    FROM accounts
    """

    return Query(query=query)


def get_transaction(id: UUID) -> Query:
    query = """
    SELECT id, date, amount, description, account, category, source
    FROM transactions
    WHERE id == ?
    """
    parameters = [id]

    return Query(query=query, parameters=parameters)


def get_recurrent_expenses() -> Query:
    query = """
    SELECT id, amount, description, account, category, last_generated
    FROM recurrent_expenses
    ORDER BY last_generated ASC
    """

    return Query(query=query)


def get_planned_expenses() -> Query:
    query = """
    SELECT id, due_date, expected_amount, description, account, category, is_due
    FROM planned_expenses
    ORDER BY due_date ASC
    """

    return Query(query=query)


def get_recurrent_expenses_totals() -> Query:
    query = """
    SELECT
        COUNT(*) AS items,
        COALESCE(SUM(amount), 0) AS monthly_total
    FROM recurrent_expenses
    """

    return Query(query=query)


def get_accounts_totals() -> Query:
    query = """
    WITH actual AS (
        SELECT account, SUM(amount) AS actual_balance
        FROM transactions
        GROUP BY account
    ),
    planned AS (
        SELECT account, SUM(expected_amount) AS planned_balance
        FROM planned_expenses
        GROUP BY account
    )
    SELECT
        a.name AS account_name,
        COALESCE(act.actual_balance, 0) AS actual_balance,
        COALESCE(act.actual_balance, 0) - COALESCE(pl.planned_balance, 0) AS projected_balance
    FROM accounts a
    LEFT JOIN actual act ON act.account = a.name
    LEFT JOIN planned pl ON pl.account = a.name
    ORDER BY a.name
    """

    return Query(query=query)


def get_transaction_summary_between(start: datetime.date, end: datetime.date) -> Query:
    query = """
    SELECT
        COUNT(*) AS n_transactions,
        COALESCE(SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END), 0.0) AS total_income,
        COALESCE(SUM(CASE WHEN amount < 0 THEN amount ELSE 0 END), 0.0) AS total_expense,
        COALESCE(SUM(amount), 0.0) AS net_change
    FROM transactions
    WHERE date >= ? AND date <= ?
    """
    parameters = [start, end]

    return Query(query=query, parameters=parameters)


def get_planned_expense(id: UUID) -> Query:
    query = """
    SELECT id, due_date, expected_amount, description, account, category, is_due
    FROM planned_expenses
    WHERE id == ?
    """
    parameters = [id]

    return Query(query=query, parameters=parameters)


def get_recurrent_expense(id: UUID) -> Query:
    query = """
    SELECT id, amount, description, account, category, last_generated
    FROM recurrent_expenses
    WHERE id == ?
    """
    parameters = [id]

    return Query(query=query, parameters=parameters)


def update_recurrent_expense_last_generated(
    id: UUID,
    last_generated: datetime.date,
) -> Query:
    query = """
    UPDATE recurrent_expenses
    SET last_generated = ?
    WHERE id = ?
    """
    parameters = [last_generated, id]

    return Query(query=query, parameters=parameters)


def update_planned_expenses_is_due() -> Query:
    query = """
    UPDATE planned_expenses
    SET is_due = (due_date <= CURRENT_DATE)
    """

    return Query(query=query)


def start_batch() -> Query:
    return Query(query="BEGIN")


def commit_batch() -> Query:
    return Query(query="COMMIT")
