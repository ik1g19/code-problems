# Quick Start Guide

## 🚀 Fast Setup (5 minutes)

### Using Docker (Recommended)
```bash
# In the backend directory
docker-compose up --build

# Wait for all services to be healthy (~30s)
# Then in another terminal:
curl http://localhost:8000/health
```

### Using Local Python
```bash
# Install dependencies
pip install -r requirements.txt

# Terminal 1: Start API
uvicorn app.main:app --reload

# Terminal 2: Start RQ worker
rq worker

# Terminal 3: Run tests
pytest tests/ -v
```

## 📝 Test Submission Flow

```bash
# 1. List problems
curl http://localhost:8000/problems | jq

# 2. Get problem details (e.g., problem 1 - "Two Sum")
curl http://localhost:8000/problems/1 | jq

# 3. Submit Python code that reads from stdin
curl -X POST http://localhost:8000/submissions \
  -H "Content-Type: application/json" \
  -d '{
    "problem_id": 3,
    "code": "s = input()\nprint(s[::-1])"
  }' | jq

# Save the returned ID (e.g., 1)

# 4. Poll for results (after 1-2 seconds)
curl http://localhost:8000/submissions/1 | jq '.status'
# Should show: "passed" or "failed"

# Get full results
curl http://localhost:8000/submissions/1 | jq '.results'
```

## 🧪 Test Examples

### Valid Solutions
Problem 3 (Reverse String) - Input: "hello" → Output: "olleh"
```python
# Simple 1-liner
s = input()
print(s[::-1])
```

Problem 2 (Valid Parentheses)
```python
s = input()
stack = []
pairs = {'(': ')', '{': '}', '[': ']'}
for char in s:
    if char in pairs:
        stack.append(char)
    elif stack and pairs[stack[-1]] == char:
        stack.pop()
    else:
        print("False")
        exit()
print("True")
```

### Invalid/Failing Solutions
```python
# Timeout (will fail)
import time
time.sleep(20)

# Wrong output
print("wrong")

# Syntax error
print("unclosed

# Runtime error
print(1/0)
```

## 🔍 Understanding Test Cases

Each problem has visible and hidden test cases:
- **Visible**: Shown in problem details for reference
- **Hidden**: Run during submission to verify correctness

Example response for problem 3 (Reverse String):
```json
{
  "id": 3,
  "title": "Reverse String",
  "description": "...",
  "difficulty": "easy",
  "category": "string",
  "test_cases": [
    {
      "id": 7,
      "input_data": "hello",
      "expected_output": "olleh"
    },
    {
      "id": 8,
      "input_data": "a",
      "expected_output": "a"
    }
  ]
}
```

## 📊 Submission Statuses

- **pending**: Waiting in queue to be processed
- **running**: Currently executing
- **passed**: All test cases passed ✅
- **failed**: Some/all test cases failed ❌
- **error**: Runtime error or timeout ⚠️

## 🐛 Debugging Tips

1. **Check API is running**:
   ```bash
   curl http://localhost:8000/health
   ```

2. **View RQ worker logs** (Docker):
   ```bash
   docker logs code_problems_worker
   ```

3. **Check database seeding**:
   ```bash
   docker exec code_problems_db psql -U postgres -d code_problems -c "SELECT * FROM problems;"
   ```

4. **View submission details in database**:
   ```bash
   docker exec code_problems_db psql -U postgres -d code_problems \
     -c "SELECT id, problem_id, status, results FROM submissions;"
   ```

5. **Run tests with output**:
   ```bash
   pytest tests/ -v -s
   ```

## 💡 Architecture Decisions Explained

**Why async with polling?**
- More realistic than synchronous execution
- Can scale to many submissions
- Users can submit multiple solutions
- Mirrors real LeetCode workflow

**Why subprocess instead of Docker?**
- Faster for MVP (no container overhead)
- Simpler local development
- Sufficient for weekend project
- Can upgrade later if needed

**Why RQ instead of Celery?**
- Simpler setup, less configuration
- Redis is already a dependency
- Good for MVP scope
- Easy to extend

## 📈 Next Steps for Extension

After the MVP works:

1. **Add more problems** - Edit `app/db/init_db.py`
2. **Add user auth** - Create User model, add JWT tokens
3. **Support more languages** - Modify executor to handle Python/JS/Java
4. **Add problem creation UI** - Simple admin panel
5. **Deploy to cloud** - Heroku, AWS, or DigitalOcean

## 🎯 Portfolio Highlights

This project demonstrates:
- ✅ RESTful API design
- ✅ Async job queue architecture
- ✅ Database design & ORM usage
- ✅ Docker containerization
- ✅ Comprehensive testing
- ✅ Code execution & sandboxing concepts
- ✅ Scalable system design
- ✅ Clean code architecture

Perfect for interviews! Be ready to discuss:
- How would you add user authentication?
- How would you scale this to 1M submissions/day?
- How would you handle malicious code?
- Why did you choose RQ over Celery?
- How would you add multi-language support?
