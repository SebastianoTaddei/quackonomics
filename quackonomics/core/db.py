from pathlib import Path
from typing import Any

import duckdb
from platformdirs import user_data_dir

from quackonomics.core import appinfo
from quackonomics.core import queries
from quackonomics.core.enums import TransactionCategory, TransactionSource
from quackonomics.utils import dateutils


QueryResult = tuple[list[str], list[tuple[Any, ...]]]


class Database:
    _conn: duckdb.DuckDBPyConnection

    def __init__(self) -> None:
        self._conn = Database._connect()
        self._init_schema()
        self.settle_recurrent_expenses()
        self.execute(queries.update_planned_expenses_is_due())

    @staticmethod
    def _default_db_path() -> Path:
        data_dir = Path(
            user_data_dir(
                appname=appinfo.APP_NAME,
                appauthor=appinfo.AUTHOR,
                version=appinfo.VERSION,
            )
        )
        data_dir.mkdir(parents=True, exist_ok=True)
        return data_dir / "quack.db"

    @staticmethod
    def _connect() -> duckdb.DuckDBPyConnection:
        path = Database._default_db_path()
        conn = duckdb.connect(path)
        conn.execute("PRAGMA enable_progress_bar=false")
        conn.execute("PRAGMA threads=4")

        return conn

    def _init_schema(self) -> None:
        self.execute(queries.create_table_transactions())
        self.execute(queries.create_table_planned_expenses())
        self.execute(queries.create_table_recurrent_expenses())
        self.execute(queries.create_table_accounts())

    def settle_recurrent_expenses(self) -> None:
        current_month = dateutils.current_month()

        self.execute(queries.start_batch())

        _, rows = self.execute(queries.get_recurrent_expenses())

        for id, amount, description, account, category, last_generated in rows:
            if last_generated is None:
                next_month = current_month
            else:
                next_month = dateutils.next_month(last_generated)

            next_last_generated = None
            while next_month <= current_month:
                self.execute(
                    queries.add_transaction(
                        date=next_month,
                        amount=amount,
                        description=description,
                        account=account,
                        category=TransactionCategory(category),
                        source=TransactionSource.recurring,
                    )
                )

                next_last_generated = next_month
                next_month = dateutils.next_month(next_month)

            if next_last_generated is not None:
                self.execute(
                    queries.update_recurrent_expense_last_generated(
                        id=id, last_generated=next_last_generated
                    )
                )

        self.execute(queries.commit_batch())

    def execute(self, query: queries.Query) -> QueryResult:
        cur = self._conn.execute(query=query.query, parameters=query.parameters)
        columns = [desc[0] for desc in cur.description]
        rows = cur.fetchall()
        return columns, rows


db = Database()
