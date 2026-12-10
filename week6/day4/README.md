# Week 6 · Day 4 — Tool calling, validation and grounding

This folder contains the Day 4 exercises about inspecting a tool invocation,
testing missing information, validating tool input directly, adding a synthetic
order and changing a tool result.

```
week6/day4/
├── orders_api/            Express API (in-memory orders)
│   ├── app.js
│   ├── data/orders.js     A104 + A407 records
│   └── routes/orders.js   GET /orders/:orderId, PATCH /orders/:orderId
├── assistant/             Python tool-calling layer
│   ├── tools.py           schema, validation, execute_tool, answer
│   ├── demo.py            Runs Exercises 1 -> 5 against the API
│   ├── test_tools.py      Pytest suite (7 tests)
│   └── requirements.txt
└── REPORT.md              Answers for each exercise
```

## Run the orders API

```bash
cd orders_api
npm install
npm start                       # http://localhost:3004
```

Endpoints:

| Method | Path              | Purpose                              |
| ------ | ----------------- | ------------------------------------ |
| GET    | `/health`         | health check                         |
| GET    | `/orders/:orderId`| read one order (used by the tool)    |
| PATCH  | `/orders/:orderId`| change status (used by Exercise 5)   |

## Run the tests

```bash
cd assistant
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
python -m pytest -q             # 7 passed
```

The tests replace the HTTP transport with a fake, so they run without the
Express server. They still assert the exact endpoint URL that would be called.

## See the exercises run

Start the API, then in a second terminal:

```bash
cd assistant
python demo.py
```

The demo prints, for every submission, the tool name, arguments, handler, HTTP
endpoint, result and whether the result was used in the final answer.

## Where each responsibility lives

- **Tool schema** (`GET_ORDER_STATUS_SCHEMA`): the contract the model sees.
- **Validation** (`GetOrderStatusArgs`, `extra="forbid"`, `strict=True`): rejects
  unknown keys and non-string order ids before any handler runs.
- **Registry** (`ARGUMENT_MODELS`, `HANDLERS`): maps a tool name to its model and
  handler; an unknown name is rejected without HTTP.
- **Handler** (`_handle_get_order_status`): the only code that builds the URL
  and performs `GET /orders/:orderId`.
- **Answer** (`answer`): restates only the fields returned by the API.

See `REPORT.md` for the full answers.
