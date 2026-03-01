# Running the Clinical Documentation Assistant Locally

## Quick Start

### Prerequisites
```bash
# Python 3.9+ required
python3 --version

# Install dependencies
pip install -r requirements.txt
```

### Running the Backend

**Option 1: Using the run script (Recommended)**
```bash
python3 run_app.py
```

**Option 2: Using uvicorn directly**
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
python3 -m uvicorn app.api.main:app --host 0.0.0.0 --port 8000 --reload
```

**Option 3: Using the bash script**
```bash
./run_backend.sh
```

### Access the Application

Once the server is running:
- **API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### Testing the API

```bash
# Test health endpoint
curl http://localhost:8000/health

# Test privacy validation
curl -X POST http://localhost:8000/validate \
  -H "Content-Type: application/json" \
  -d '{
    "clinical_note": "Patient ID: SYNTH-001, Chief Complaint: Headache"
  }'
```

### Common Issues

#### Issue: "ModuleNotFoundError: No module named 'config'"
**Solution**: Make sure you're running from the project root directory and PYTHONPATH is set:
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

#### Issue: "Address already in use"
**Solution**: Kill the process using port 8000:
```bash
lsof -ti:8000 | xargs kill -9
```

#### Issue: Missing dependencies
**Solution**: Install all requirements:
```bash
pip install -r requirements.txt
```

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_privacy_guardian.py

# Run with verbose output
pytest -v -s
```

### Environment Variables

Create a `.env` file in the project root (optional):
```bash
# AWS Configuration
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret

# Bedrock Configuration
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
```

### Stopping the Server

Press `CTRL+C` in the terminal where the server is running.

