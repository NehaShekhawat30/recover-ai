# Failed-Subscription Recovery Agent

A production-grade backend system built for the Razorpay Hackathon that intelligently and compliantly recovers revenue from failed recurring payments.

Unlike generic retry engines, this system parses India-rails specific signals to diagnose the true failure reason (e.g. distinguishing insufficient funds from issuer downtime), and applies a rules-based policy overlaid with strict compliance constraints (like RBI e-Mandate limits and NACH timing) to pick an actionable recovery step.

## Features
- **Heuristic Diagnosis**: Detects issuer downtime by analyzing failure spikes across banks, rather than blindly trusting the decline code.
- **Compliance Engine**: Intercepts policy decisions to enforce RBI ₹15,000 AFA requirements, NACH non-working day rules, and contact fatigue limits.
- **Probabilistic Simulator**: Proves the value of the engine by mocking realistic success/failure rates based on the chosen recovery action.
- **Audit Trail API**: Exposes an immutable ledger of every decision, its reasoning (including compliance overrides), and the financial outcome.

## Getting Started

### Prerequisites
- Python 3.10+
- (Optional) PostgreSQL - The project is currently configured to use SQLite out-of-the-box for easy demoing. To switch to Postgres, update the `DATABASES` setting in `recovery_project/settings.py`.

### Installation

1. Clone the repository:
   ```bash
   git clone <your-repo-url>
   cd <your-repo-name>
   ```

2. Create a virtual environment and activate it:
   ```bash
   python -m venv .venv
   # Windows:
   .\.venv\Scripts\Activate.ps1
   # macOS/Linux:
   source .venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run migrations to setup the database:
   ```bash
   python manage.py migrate
   ```

### Running the Demo

1. **Generate Synthetic Data**:
   This command creates a realistic batch of failed subscription events spanning various India-rails edge cases.
   ```bash
   python manage.py generate_synthetic_data
   ```

2. **Run the Recovery Pipeline**:
   This processes the pending events through the detect -> diagnose -> decide -> act pipeline.
   ```bash
   python manage.py run_batch_recovery
   ```

3. **View the Dashboard & API**:
   Start the local development server:
   ```bash
   python manage.py runserver
   ```
   - Open your browser to `http://127.0.0.1:8000/` to see the **Metrics Dashboard** ("$X recovered of $Y at risk").
### Testing with Custom Data (For Judges)
You can ingest your own Webhook payloads or JSON data by sending a `POST` request to the Events API endpoint.

```bash
curl -X POST http://127.0.0.1:8000/api/v1/events/ \
-H "Content-Type: application/json" \
-d '{
    "customer_id": "judge_test_01",
    "bank_name": "HDFC",
    "amount": "16000.00",
    "decline_code": "BAD_REQUEST_ERROR_ACCOUNT_INSUFFICIENT_BALANCE",
    "timestamp": "2026-10-21T10:00:00Z"
}'
```
After posting your events, click the "2. Run Recovery Agent" button on the dashboard to process them through the compliance engine!

## Project Structure
- `recovery_agent/models.py`: Database schema for Events, Cases, and AuditLogs.
- `recovery_agent/services.py`: The core orchestrator pipeline.
- `recovery_agent/rules.py`: The base decision engine mapping categories to actions.
- `recovery_agent/compliance.py`: The compliance engine that overrides base policies based on RBI/NACH rules.
- `recovery_agent/simulator.py`: Probabilistic engine mocking real-world recovery outcomes.
