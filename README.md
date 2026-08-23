# Failed-Subscription Recovery Agent (Multi-Domain)

A production-grade backend system built for the Razorpay Hackathon that intelligently and compliantly recovers revenue across three distinct domains: **Failed Subscriptions**, **Checkout Abandonment**, and **B2B Receivables**.

Unlike generic retry engines, this system parses India-rails specific signals and domain-specific heuristics to diagnose the true reason for a failed payment. It then applies a rules-based policy overlaid with strict compliance constraints (like RBI e-Mandate limits, NACH timing, and Spam prevention) to pick an actionable recovery step—routing all outcomes to a unified immutable ledger.

## Multi-Domain Capabilities
1. **Domain 1: Subscription Failures**
   - Diagnoses bank decline codes (e.g. issuer downtime vs insufficient funds).
   - Enforces RBI ₹15,000 AFA requirements and NACH weekend bans.
   - Includes a **Promise-to-Pay Tracker** that evaluates manual pledges.
2. **Domain 2: Checkout Abandonment**
   - Recycles the core pipeline to support anonymous session tracking.
   - Diagnoses price hesitation vs standard distraction based on cart value.
   - Enforces strict contact fatigue limits to prevent spamming users.
3. **Domain 3: B2B Receivables Chaser**
   - Targets high-value overdue invoices natively.
   - Namespaces compliance so aggressive B2B actions (legal notices, executive calls) bypass strict consumer limits, while still respecting business hours/weekends.

## Core Architecture
- **Detect & Diagnose**: Understands *why* the drop occurred using context-aware heuristics.
- **Compliance Engine**: Intercepts policy decisions to enforce legal, spam, and timing rules before any action is executed.
- **Probabilistic Simulator**: Proves the value of the engine by mocking realistic success/failure rates based on the chosen recovery action.
- **Audit Trail API**: Exposes an immutable ledger of every decision, its reasoning (including compliance overrides), and the financial outcome.

## Getting Started

### Prerequisites
- Python 3.10+
- (Optional) PostgreSQL - The project is configured to use SQLite out-of-the-box for easy demoing. To switch to Postgres, update the `DATABASES` setting in `recovery_project/settings.py`.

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
   This command creates a realistic batch of multi-domain events (subscriptions, checkouts, B2B invoices).
   ```bash
   python manage.py generate_synthetic_data
   ```

2. **Run the Recovery Pipeline**:
   This processes the pending events through the detect -> diagnose -> decide -> act pipeline.
   ```bash
   python manage.py run_batch_recovery
   ```
   
3. **Evaluate Promises**:
   Run the side-tracker that audits manual pledges:
   ```bash
   python manage.py evaluate_promises
   ```

4. **View the Dashboard & API**:
   Start the local development server:
   ```bash
   python manage.py runserver
   ```
   - Open your browser to `http://127.0.0.1:8000/` to see the **Metrics Dashboard** displaying separated revenue streams and the live audit log.

### Testing with Custom Data (For Judges)
You can ingest your own Webhook payloads or JSON data by sending a `POST` request to the Events API endpoint.

```powershell
# PowerShell Example:
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/events/" -Method POST -Headers @{"Content-Type"="application/json"} -Body '{"customer_id": "test_user_007", "bank_name": "HDFC", "amount": "16000.00", "decline_code": "BAD_REQUEST_ERROR_ACCOUNT_INSUFFICIENT_BALANCE", "timestamp": "2026-08-20T10:00:00Z"}'
```
After posting your events, click the "2. Run Recovery Agent" button on the dashboard to process them through the compliance engine!

## Project Structure
- `recovery_agent/models.py`: Database schema (Events, Checkouts, Invoices, Cases, AuditLogs).
- `recovery_agent/services.py`: The core orchestrator pipeline.
- `recovery_agent/rules.py`: The base decision engine mapping categories to actions.
- `recovery_agent/compliance.py`: The compliance engine that overrides base policies based on RBI/NACH/Spam rules.
- `recovery_agent/simulator.py`: Probabilistic engine mocking real-world recovery outcomes.
