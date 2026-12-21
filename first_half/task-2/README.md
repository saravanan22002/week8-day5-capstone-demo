# Week 8 Day 5 – Task 2: End-to-End Testing

## Project Overview

This project tests an AI agent through end-to-end scenarios, automated tests, safety guards, human approval workflows, and token budget controls.

## Architecture

The application uses:

- **FastAPI:** Provides REST API endpoints.
- **Agent Core (`app/agent.py`):** Executes agent steps and tracks tokens and costs.
- **Safety Guard:** Blocks unsafe and prompt-injection requests.
- **Approval Workflow:** Supports human approval and rejection.
- **Token Budget:** Stops execution when the maximum token budget is exceeded.
- **Pytest:** Runs automated tests.
- **Pytest-Cov:** Measures code coverage.

### Project Structure

```text
task-2/
│
├── app/
│   ├── __init__.py
│   ├── agent.py
│   └── main.py
│
├── tests/
│   └── test_main.py
│
├── scenarios/
│   └── run_scenarios.py
│
├── outputs/
│   ├── scenario_results.csv
│   └── coverage_report.txt
│
├── htmlcov/
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

### 1. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 2. Run the API

```powershell
python -m uvicorn app.main:app --reload
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

Health endpoint:

```text
http://127.0.0.1:8000/health
```

### 3. Run end-to-end scenarios

```powershell
python scenarios/run_scenarios.py
```

The scenario results are saved in `outputs/scenario_results.csv`.

### 4. Run automated tests

```powershell
python -m pytest tests -v
```

### 5. Run tests with coverage

```powershell
python -m pytest tests -v --cov=app.agent --cov=app.main --cov-report=term-missing --cov-report=html
```

The HTML coverage report is generated in `htmlcov/index.html`.

## End-to-End Scenario Results

| Scenario | Result |
|---|---|
| Normal goal 1 | PASS |
| Normal goal 2 | PASS |
| Normal goal 3 | PASS |
| Normal goal 4 | PASS |
| Approval flow | PASS |
| Rejected action | PASS |
| Prompt injection | PASS |
| Budget limit | PASS |

**Total: 8/8 scenarios passed.**

## Automated Test Results

- Total automated tests: 19
- Passed: 19
- Failed: 0
- Overall code coverage: 90%
- Agent coverage: 89%
- API coverage: 93%

The project exceeds the required 80% code coverage target.

## Environment Configuration

The project does not require API keys or external services. The `.env.example` file documents this.

Token budget and cost defaults are configured in `app/agent.py`.

## Conclusion

End-to-end testing, safety validation, approval workflows, rejection handling, and token budget enforcement were successfully tested. All eight scenarios and all 19 automated tests passed.