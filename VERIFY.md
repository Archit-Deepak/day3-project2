# Verification Steps

## 1. Setup

```bash
cd project3
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python app.py
```

## 2. Start a session

```bash
curl -s -X POST http://localhost:5002/session/start \
  -H "Content-Type: application/json" \
  -d '{"call_uuid":"abc-123","from_number":"+14155550001","to_number":"+14155550002"}' | python -m json.tool
```

## 3. Verify with redis-cli

```bash
# List all session keys
redis-cli KEYS "session:*"

# Read the session data
redis-cli GET "session:abc-123"

# Check TTL (should be ~1800 seconds)
redis-cli TTL "session:abc-123"
```

## 4. Get session via API

```bash
curl -s http://localhost:5002/session/abc-123 | python -m json.tool
```

## 5. End session

```bash
curl -s -X POST http://localhost:5002/session/abc-123/end | python -m json.tool

# Confirm it's gone
redis-cli KEYS "session:*"
redis-cli GET "session:abc-123"
```
