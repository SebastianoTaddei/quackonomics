# quackonomics

Welcome to `quackonomics`!

Are you tired of writing spreadsheets? Are you tired of awful personal finance
apps? Are you tired of subscriptions to personal finance tools? Then
`quackonomics` is for you! `quackonomics` is an intuitive personal finance
tracker directly in your terminal!

It is an opinionated personal finance tracker that supports:

- transactions
- recurrent monthly expenses
- planned expenses

That is it. Why so few options? Because I believe you don't need anything else.
Even planned expenses could be omitted, but for now I still find them useful.
Obviously these features may not be enough for you, and that is why this
project is open-source. If you want other functionality: fork it, copy it, or
make a PR. Simple.

## Installation

For now I don't plan to put this project on `pypi`, so simply clone this repo and:

```bash
pip install quackonomics
```

You will now have access to the `quack` command, which opens the TUI (you will
likely need a decent terminal to make it look as it should).

## Internals

`quackonomics` is built around two key concepts: the database and the TUI. I
have made great efforts to keep them separate, this way you can easily use just
the `quackonomics.core` module and script away, no TUI needed.

At its core, lies a [DuckDB](https://duckdb.org) database. Why? I just wanted
to learn it honestly. Turns out it's really cool so go check it out!

To view and interact with the database you can use the TUI, just
`quackonomics.core` from Python, or the incredible
[Duck-UI](https://duckui.com).

## License

[MIT License](./LICENSE)
