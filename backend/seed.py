import random
from datetime import datetime, timedelta
import uuid

from sqlalchemy.orm import Session
from models import engine, init_db, Customer, Subscription, PaymentAttempt

# Distribution of failure reasons based on requirements
# insufficient funds ~40%, expired/blocked card ~25%, bank server decline ~20%, risk flag ~10%, other ~5%
FAILURE_REASONS = [
    ("insufficient_funds", "Account balance too low"),
    ("insufficient_funds", "Not enough credit"),
    ("expired_card", "Card has expired"),
    ("blocked_card", "Card stolen or lost"),
    ("bank_decline", "Issuer network unavailable"),
    ("bank_decline", "Do not honor"),
    ("risk_flag", "Suspected fraud"),
    ("risk_flag", "High risk transaction blocked by rules"),
    ("other", "Invalid merchant"),
    ("other", "Format error")
]
FAILURE_WEIGHTS = [0.2, 0.2, 0.125, 0.125, 0.1, 0.1, 0.05, 0.05, 0.025, 0.025]

def get_weighted_failure():
    return random.choices(FAILURE_REASONS, weights=FAILURE_WEIGHTS, k=1)[0]

def seed_data():
    init_db()
    with Session(engine) as session:
        # Clear existing
        session.query(PaymentAttempt).delete()
        session.query(Subscription).delete()
        session.query(Customer).delete()
        
        num_records = random.randint(80, 150)
        
        for i in range(num_records):
            is_high_value = (i == 0 or random.random() > 0.8) # 20% are high-value
            is_opted_out = (i == 1) # Guarantee at least one opted-out
            
            if is_high_value:
                customer_type = "B2B"
                plan = "Enterprise"
                b2b_names = ["Acme Corp", "Globex Inc", "Initech", "Soylent Corp", "Stark Ind", "Massive Dynamic"]
                name = random.choice(b2b_names) + f" #{i}"
            else:
                customer_type = "B2C"
                plan = "Pro" if random.random() > 0.5 else "Basic"
                name = f"Customer {i+1}"
                
            customer = Customer(
                name=name,
                plan=plan,
                customer_type=customer_type,
                contact_prefs=random.choice(['email']), # B2B prefers email usually, but we'll randomize contact prefs below if B2C
            )
            if customer_type == "B2C":
                customer.contact_prefs = random.choice(['sms', 'email', 'whatsapp'])
                
            customer.timezone = random.choice(['Asia/Kolkata', 'America/New_York', 'Europe/London'])
            customer.opted_out = is_opted_out
            
            session.add(customer)
            session.flush() # get customer.id
            
            # High value threshold is 5000
            mrr = random.uniform(500, 4000)
            if is_high_value:
                mrr = random.uniform(6000, 10000)
                
            subscription = Subscription(
                customer_id=customer.id,
                mrr_value=mrr,
                status="past_due",
                next_billing_date=datetime.utcnow() - timedelta(days=random.randint(1, 180))
            )
            session.add(subscription)
            session.flush() # get subscription.id
            
            # Add past successful payments (to help LLM predict best retry time)
            for m in range(1, 4):
                success_date = subscription.next_billing_date - timedelta(days=30*m)
                # Success usually around 10 AM local or something, we'll just randomize somewhat
                success_date = success_date.replace(hour=random.randint(9, 14), minute=random.randint(0, 59))
                session.add(PaymentAttempt(
                    subscription_id=subscription.id,
                    timestamp=success_date,
                    result="success"
                ))
                
            # Add the recent failed payment(s)
            num_failures = random.choice([1, 1, 2, 3]) # Some have multiple recent failures
            for f in range(num_failures):
                fail_date = subscription.next_billing_date + timedelta(hours=12*f)
                code, reason = get_weighted_failure()
                session.add(PaymentAttempt(
                    subscription_id=subscription.id,
                    timestamp=fail_date,
                    result="failed",
                    decline_code=code,
                    gateway_reason=reason
                ))
                
            # Randomly simulate that some of these past failures were already "recovered" historically
            # so that we have historical data for the trend graph.
            if random.random() > 0.6: # 40% are already recovered
                subscription.status = "active"
                from models import RecoveryAction
                # Create a fake recovery action 1 day after the failure
                recovery_date = fail_date + timedelta(days=1)
                if recovery_date > datetime.utcnow():
                    recovery_date = datetime.utcnow()
                session.add(RecoveryAction(
                    subscription_id=subscription.id,
                    action_type=random.choice(["smart_retry", "whatsapp_nudge", "email_nudge"]),
                    reasoning="Simulated historical recovery.",
                    outcome="recovered",
                    cost_estimate=0.15,
                    timestamp=recovery_date
                ))
                
        session.commit()
        print(f"Successfully seeded {num_records} customers/subscriptions.")

if __name__ == "__main__":
    seed_data()
