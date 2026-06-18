# EPDS API

This API provides access to the EPDS (Edinburgh Postnatal Depression Scale) assessment engine.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the API:
   ```bash
   python api.py
   ```
   The API will be available at `http://localhost:8000`.

## Deployment

To host this API for public access:

1. **Choose a Provider:** Heroku, Render, AWS, or DigitalOcean are common choices.
2. **Environment Variables:** Ensure `SUPABASE_URL` and `SUPABASE_KEY` are set on the hosting provider.
3. **Production Server:** Use `uvicorn` with multiple workers (e.g., behind Gunicorn):
   ```bash
   pip install gunicorn
   gunicorn -w 4 -k uvicorn.workers.UvicornWorker api:app
   ```

## Mobile App Access

Once hosted, your mobile app will connect using a **Base URL** provided by your host (e.g., `https://your-api.herokuapp.com`).

### Example (JavaScript/React Native):
```javascript
const BASE_URL = "https://your-api.herokuapp.com";

// Fetch Questions
const response = await fetch(`${BASE_URL}/questions`);
const questions = await response.json();

// Submit Assessment
const result = await fetch(`${BASE_URL}/evaluate`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    user_id: "user_123",
    answers: { "1": 0, "2": 1, ... }
  })
});
```

### GET `/`
Returns a welcome message and a list of available endpoints.

### GET `/questions`
Returns all assessment questions and their options.

### GET `/docs`
FastAPI automatically generates interactive documentation at this endpoint. You can test the API directly from your browser here.

### POST `/evaluate`
Submits assessment answers and returns the score and risk tier.

**Payload:**
```json
{
  "user_id": "phone_number_or_id",
  "answers": {
    "1": 0,
    "2": 1,
    ...
    "10": 3
  }
}
```
*Note: Keys are question numbers (1-10) as strings/integers, values are option indices (0-3).*

**Response:**
```json
{
  "status": "success",
  "score": 10,
  "risk_tier": "MONITOR_RESOURCE",
  "q10_override": false,
  "record_id": "uuid-string"
}
```
