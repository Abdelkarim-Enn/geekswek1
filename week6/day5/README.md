# Week 6 · Day 5 — Agent loop, dependent tools and limits

This folder contains the Day 5 agent exercises: following a dependent tool
sequence, comparing request shapes, handling missing information, batching
independent calls, enforcing a model-call limit and handling a nonexistent
order.

```
week6/day5/
├── orders_api/            Express API (port 3005)
│   ├── app.js
│   ├── data/orders.js     A104 (shipped), A205 (processing), A407 (processing)
│   ├── data/policies.js   delivery-delay policies by status
│   └── routes/            /orders/:orderId and /policies/search
├── assistant/
│   ├── tools.py           schemas, validation, execute_tool (HTTP boundary)
│   ├── agent.py           run_agent loop + model-call budget
│   ├── scripted.py        deterministic scripted clients for each scenario
│   ├── demo.py            runs Exercises 1 -> 6
│   ├── test_agent.py      Pytest suite (8 tests)
│   └── requirements.txt
└── REPORT.md              Answers for each exercise
```

## Run the API

```bash
cd orders_api
npm install
npm start                       # http://localhost:3005
```

Endpoints:

| Method | Path                    | Purpose                              |
| ------ | ----------------------- | ------------------------------------ |
| GET    | `/health`               | health check                         |
| GET    | `/orders/:orderId`      | read one order (404 when absent)     |
| GET    | `/policies/search`      | policy search by `q` and/or `status` |
| PATCH  | `/orders/:orderId`      | change status (test helper)          |

## Run the tests

```bash
cd assistant
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
python -m pytest -q             # 8 passed
```

Tests replace `tools._http_get_json`, so they run without Express.

## See the exercises run

Start the API, then in a second terminal:

```bash
cd assistant
python demo.py
```

Every scenario uses a **scripted client**, so the output is deterministic and no
model API key is needed. The loop itself only needs `client.messages.create` to
return `stop_reason` and `content` blocks.

## How the loop works

- **Model call**: `client.messages.create(model, system, tools, messages)`.
- **Tool request**: `stop_reason == "tool_use"`; each `tool_use` block is passed to
  `tools.execute_tool`, which validates arguments and makes the HTTP request.
- **Tool result**: appended as a `tool_result` block and the loop calls the model
  again.
- **Budget**: `run_agent(..., max_model_calls=N)` stops with
  `status="stopped"` and `stop_reason="model_call_limit"`. If the budget is used
  up by the tool-requesting response, the tool is **not** executed because no
  model call remains to interpret the result.

See `REPORT.md` for the full answers.
