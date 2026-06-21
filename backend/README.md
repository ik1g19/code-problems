# LeetCode-Style Platform - MVP Implementation

A Python-based code execution platform built with FastAPI, PostgreSQL, and Redis. Users can submit code solutions, which are executed against test cases and automatically graded.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      FastAPI REST API                       │
│  - POST /submissions - Submit code                          │
│  - GET /submissions/{id} - Poll for results                 │
│  - GET /problems - List all problems                        │
│  - GET /problems/{id} - Get problem details                 │
└──────────────────────┬──────────────────────────────────────┘
                       │
         ┌─────────────┴──────────────┬──────────────┐
         │                            │              │
    ┌────▼────┐                 ┌────▼────┐   ┌────▼──────┐
    │PostgreSQL│                │  Redis  │   │  RQ Queue │
    │Database  │                │ Broker  │   │  Manager  │
    └──────────┘                └────┬────┘   └────────────┘
                                     │
                            ┌────────▼────────┐
                            │  RQ Worker(s)   │
                            │  Code Executor  │
                            │ (subprocess)    │
                            └─────────────────┘
```

## MVP Features

- **Problem Management**: Pre-loaded sample problems with visible + hidden test cases
- **Code Submission**: Users submit Python code for async execution
- **Async Execution**: RQ-based job queue for handling code execution
- **Result Polling**: Users poll for submission status and results
- **Test Case Validation**: Output comparison with whitespace normalization
- **Timeout Handling**: 10-second timeout per submission to prevent infinite loops

## Tech Stack

- **Backend**: FastAPI + Uvicorn
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Job Queue**: Redis + RQ (Redis Queue)
- **Testing**: Pytest
- **Containerization**: Docker & Docker Compose

## Project Structure

```
backend/
├── app/
│   ├── main.py                 # FastAPI app entry point
│   ├── db/
│   │   ├── base.py            # SQLAlchemy Base
│   │   ├── config.py          # Database connection
│   │   ├── init_db.py         # Seed data initialization
│   │   └── utils.py           # Database utilities
│   ├── models/                # SQLAlchemy ORM models
│   │   ├── problem.py
│   │   ├── test_case.py
│   │   └── submission.py
│   ├── schemas/               # Pydantic validation schemas
│   │   ├── problem.py
│   │   ├── test_case.py
│   │   └── submission.py
│   ├── api/                   # FastAPI route handlers
│   │   ├── problems.py
│   │   └── submissions.py
│   ├── services/              # Business logic
│   │   └── submission_service.py
│   └── workers/               # RQ job handlers
│       └── executor.py        # Code execution logic
├── tests/
│   ├── test_executor.py       # Unit tests for code executor
│   └── test_api.py           # Integration tests for API
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Local Setup & Testing

### Option 1: Docker (Recommended for MVP)

**Prerequisites**: Docker and Docker Compose installed

1. **Build and start all services**:
   ```bash
   docker-compose up --build
   ```

   This will start:
   - PostgreSQL (localhost:5432)
   - Redis (localhost:6379)
   - FastAPI server (localhost:8000)
   - RQ worker (processes jobs)

2. **Verify services are running**:
   ```bash
   curl http://localhost:8000/health
   # Expected: {"status":"ok"}
   ```

3. **Test the API**:
   ```bash
   # List problems
   curl http://localhost:8000/problems | python -m json.tool

   # Get problem details
   curl http://localhost:8000/problems/1 | python -m json.tool

   # Submit code
   curl -X POST http://localhost:8000/submissions \
     -H "Content-Type: application/json" \
     -d '{
       "problem_id": 1,
       "code": "# Two Sum Solution\narr = list(map(int, input().split()))\ntarget = int(input())\nfor i in range(len(arr)):\n    for j in range(i+1, len(arr)):\n        if arr[i] + arr[j] == target:\n            print(f\"{i} {j}\")\n            exit()"
     }' | python -m json.tool
   ```

   This returns:
   ```json
   {
     "id": 1,
     "problem_id": 1,
     "status": "pending",
     "created_at": "2024-06-20T..."
   }
   ```

4. **Poll for results** (wait 1-2 seconds first):
   ```bash
   curl http://localhost:8000/submissions/1 | python -m json.tool
   ```

   Once completed, you'll see:
   ```json
   {
     "id": 1,
     "problem_id": 1,
     "status": "passed",
     "execution_time_ms": 45,
     "passed_count": 3,
     "total_count": 3,
     "results": [
       {
         "test_case_id": 1,
         "passed": true,
         "expected_output": "0 1",
         "actual_output": "0 1",
         "error": null
       }
     ]
   }
   ```

5. **Stop services**:
   ```bash
   docker-compose down
   ```

### Option 2: Local Python Development (Alternative)

**Prerequisites**: Python 3.11+, PostgreSQL 15, Redis 7

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up local PostgreSQL & Redis**:
   ```bash
   # On macOS with Homebrew:
   brew install postgresql redis
   brew services start postgresql
   brew services start redis

   # On Linux (Ubuntu/Debian):
   sudo apt-get install postgresql redis-server
   sudo systemctl start postgresql
   sudo systemctl start redis-server
   ```

3. **Configure environment** (optional):
   ```bash
   export DATABASE_URL="postgresql://postgres:password@localhost/code_problems"
   export REDIS_URL="redis://localhost:6379"
   ```

4. **Start FastAPI server** (one terminal):
   ```bash
   cd backend
   uvicorn app.main:app --reload --port 8000
   ```

5. **Start RQ worker** (separate terminal):
   ```bash
   cd backend
   rq worker -u redis://localhost:6379
   ```

6. **Run tests** (another terminal):
   ```bash
   cd backend
   pytest tests/ -v
   ```

## API Endpoints

### Problems

**GET /problems**
- List all problems
- Response: `[{id, title, difficulty, category}]`

**GET /problems/{problem_id}**
- Get problem details with visible test cases
- Response: `{id, title, description, difficulty, category, test_cases: [{id, input_data, expected_output}]}`

### Submissions

**POST /submissions**
- Submit Python code for a problem
- Request: `{problem_id: int, code: string}`
- Response: `{id, problem_id, status, created_at}`
- Status values: `pending, running, passed, failed, error`

**GET /submissions/{submission_id}**
- Get submission results and status
- Response:
  ```json
  {
    "id": 1,
    "problem_id": 1,
    "status": "passed",
    "execution_time_ms": 50,
    "error_message": null,
    "passed_count": 3,
    "total_count": 3,
    "results": [
      {
        "test_case_id": 1,
        "passed": true,
        "expected_output": "...",
        "actual_output": "...",
        "error": null
      }
    ],
    "created_at": "2024-06-20T...",
    "completed_at": "2024-06-20T..."
  }
  ```

## Testing

### Unit Tests (Executor)
Tests the core code execution logic: success, failures, timeouts, runtime errors

```bash
pytest tests/test_executor.py -v
```

### Integration Tests (API)
Tests full submission workflow: problem listing, code submission, polling

```bash
pytest tests/test_api.py -v
```

### Run All Tests
```bash
pytest tests/ -v
```

## Sample Workflow (Quick Test)

1. **Start services** (Docker):
   ```bash
   docker-compose up --build
   ```

2. **Submit valid code** (in new terminal):
   ```bash
   curl -X POST http://localhost:8000/submissions \
     -H "Content-Type: application/json" \
     -d '{
       "problem_id": 3,
       "code": "s = input()\nprint(s[::-1])"
     }'
   # Returns: {"id": X, "status": "pending", ...}
   ```

3. **Check results after 1-2 seconds**:
   ```bash
   curl http://localhost:8000/submissions/X
   # Returns: {"status": "passed", "passed_count": 3, "total_count": 3, ...}
   ```

## Extensibility & Future Phases

The MVP is designed to be extended. Key areas for future development:

### Phase 2: Multi-Language Support
- Add Python, JavaScript, Java support
- Modify executor to detect language from problem type
- Use language-specific Docker images or interpreters

### Phase 3: User Authentication
- Add user model with JWT authentication
- Track user submissions history
- Add user profiles with difficulty preferences

### Phase 4: Problem Management UI
- Admin panel to create/edit problems
- Difficulty ratings and categories
- Problem editorial and solutions

### Phase 5: Leaderboard & Gamification
- User leaderboard (by problems solved, speed)
- Badges/achievements
- Problem contests

### Phase 6: Advanced Features
- Code sandboxing (Docker per submission)
- Memory/CPU limiting
- Code plagiarism detection
- Problem difficulty ratings based on acceptance rate

## Development Notes

### Design Decisions

1. **Async with Polling**: Used RQ + Redis for true async execution. Users poll `/submissions/{id}` for results. Alternatives: WebSockets for real-time updates, or email notifications.

2. **Simple Subprocess Execution**: No Docker container isolation for MVP to keep setup simple. Trade-off: security risk if running in production. Future: use Docker containers for each submission.

3. **Visible vs Hidden Tests**: Test cases have a `visible` flag. Visible tests shown in problem details, hidden tests run but counts not disclosed in individual results.

4. **Whitespace Normalization**: Both expected and actual output are stripped of leading/trailing whitespace before comparison. Handles most formatting issues.

5. **Pre-seeded Problems**: For MVP, problems are hardcoded in `init_db.py`. No admin UI to create problems yet.

## Troubleshooting

### Database Connection Error
```
psycopg2.OperationalError: could not connect to server
```
**Solution**: Ensure PostgreSQL is running and DATABASE_URL is correct

### Redis Connection Error
```
redis.exceptions.ConnectionError: Error -2 connecting to localhost:6379
```
**Solution**: Ensure Redis is running: `redis-cli ping` should return PONG

### Submission Stays "Pending"
**Cause**: RQ worker not running
**Solution**: Start RQ worker: `rq worker -u redis://localhost:6379`

### Code Timeout Not Working
**Cause**: Timeout value too high or code not actually running
**Solution**: Check RQ worker logs and adjust timeout in `executor.py` if needed

## Performance Considerations

- **Scalability**: Multiple RQ workers can process submissions in parallel
- **Database Indexing**: Submissions indexed by status and created_at for faster queries
- **Result Storage**: Results stored as JSON in database; consider separate blob storage for large result sets

## Security Notes

⚠️ **MVP Security Considerations**:
- No input validation on code (could be improved)
- No rate limiting on submissions
- No user authentication (all submissions are anonymous)
- Code executes in same Python interpreter (could access system resources)
- No memory/CPU limits on code execution

For production deployment, implement:
- Input sanitization and validation
- Rate limiting per IP/user
- User authentication and authorization
- Code sandboxing (Docker containers)
- Resource limits (cgroups, memory quotas)
- Comprehensive logging and monitoring

## License

MIT License - Feel free to use and modify for portfolio projects.
