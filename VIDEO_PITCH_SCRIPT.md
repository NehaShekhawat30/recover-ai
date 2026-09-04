# 🎥 RecoverAI: 5-Minute Video Pitch Script (Updated & Realistic)

### 🗣️ Speaking Tips:
* Talk at a relaxed, confident, and conversational pace.
* Look at the camera during intro/outro, and point your cursor directly at UI elements as you demonstrate them.
* Total target duration: ~5 minutes.

---

### ⏱️ 0:00 – 0:45 | Introduction: The Big Problem
**(Screen: Show the clean RecoverAI Dashboard with 0 audit logs)**

> "Hi everyone! Today we're excited to show you **RecoverAI**.
> 
> Our motto is simple: *Find revenue that’s slipping away and win it back.*
> 
> If you run a subscription or SaaS business, losing money doesn't happen all at once. First, a card payment fails. Then, a renewal gets delayed. Before you know it, that customer is gone and your monthly recurring revenue takes a direct hit.
> 
> Normally, fixing this takes hours of manual work: deciphering cryptic banking decline codes, chasing finance teams, or guessing when to retry cards.
> 
> We built an Autonomous AI Revenue Recovery Agent that fixes this entire loop on autopilot: it catches the failed payment the second it happens, diagnoses what went wrong, and executes the right intervention to recover the money without damaging customer relationships."

---

### ⏱️ 0:45 – 1:45 | Dashboard & Live Demo
**(Screen: Point at the metrics cards at the top, then click "Run Batch Recovery")**

> "Let’s look at our dashboard. Right here, you can see our tracked revenue at risk, money recovered across batches, and recovery rates. Notice our audit log is currently clean—no actions taken yet.
> 
> Watch what happens when I click **'Run Batch Recovery'**.
> 
> *(Click 'Run Batch Recovery' and watch the feed instantly populate)*
> 
> Behind the scenes, here is the architecture at work:
> 
> 1. **Detect:** Real-time Razorpay webhooks notify us the millisecond a subscription payment drops.
> 2. **Diagnose:** Our AI analyzes raw banking error codes to determine the root cause—distinguishing between temporary insufficient balance, an expired card mandate, or a risk decline.
> 3. **Decide:** The AI selects the cheapest, most effective channel to intervene through a cost-bounded waterfall.
> 
> To optimize unit economics, we even use dynamic model routing: for high-value enterprise accounts over $1,000, we route to advanced reasoning models like Claude Sonnet. For standard volume, we use high-speed models like Gemini Flash."

---

### ⏱️ 1:45 – 2:45 | Smart Actions & Real Workflows
**(Screen: Scroll down the live action feed and highlight specific cards)**

> "Our agent doesn't spam generic reminder emails to everyone. It treats different customers based on their tier and context:
> 
> * **For Enterprise B2B Clients:** It acts as an Accounts Receivable specialist. It never sends informal texts; it drafts a formal invoice reconciliation email directly for their Accounts Payable department.
> * **For Expired or Blocked Cards:** It generates a dedicated Razorpay e-Mandate update link so the customer can replace their card in one click.
> * **For Proactive Churn Prevention:** When a B2C customer on our Pro tier fails due to insufficient funds, the agent doesn't harass them. It sends an **'Offer Plan Change'** email, proactively offering a downgrade to our Basic plan so we retain them rather than forcing a churn.
> * **For Indian B2C Accounts:** When low-cost nudges fail on high-value accounts, it escalates to **Hinglish voice recovery**—generating culturally natural Hindi-English call scripts with live Razorpay payment links, ready for phone outreach.
> * **For Churn Risks:** If an account has repeated failures, the AI dynamically bundles a 10% or 15% win-back discount into the link."

---

### ⏱️ 2:45 – 3:30 | Two-Way Chat: Negotiation, Downgrades & Stopping Rules
**(Screen: Click "Simulate" on any customer in the feed. Test 1: Promise to Pay. Test 2: Price Objection / Downgrade. Test 3: Hardship.)**

> "Most reminder systems are a dumb one-way blast. RecoverAI actually listens and negotiates two-way replies.
> 
> Let's test it live. A customer replies:  
> 👉 *'I get paid on Friday, will pay then.'*  
> *(Type in modal and hit Send Reply)*  
> Look at that: the AI detected the intent, launched the **Promise-to-Pay tracker**, locked in the Friday date, and paused all further nudges until then.
> 
> Now let’s test a pricing objection:  
> 👉 *'It's too expensive, I can't afford this plan right now.'*  
> *(Type in modal and hit Send Reply)*  
> Notice the response: instead of losing the subscriber, the sentiment analyzer instantly counters with a smart retention offer:  
> *'We completely understand. If you're looking for a more affordable option, consider switching to our Basic plan: rzp.io/downgrade.'*
> 
> And if someone expresses severe hardship—like *'I lost my job, cancel immediately'*—our **hardship stopping rules** kick in, halting collection immediately and escalating safely."

---

### ⏱️ 3:30 – 4:20 | What Broke at 2 AM & Deterministic Guardrails
**(Screen: Navigate to the Guardrails tab or click into an Audit Log entry)**

> "Now, here's an honest behind-the-scenes engineering story: what happened during our stress testing.
> 
> At 2 AM, while simulating a high-volume batch of 100+ concurrent payment failures, our primary LLM API hit a sudden rate limit. The agent stalled.
> 
> To guarantee financial reliability, we engineered an **Autonomous Rule-Based Fallback Engine**. The moment an external AI API times out or throws an error, our system seamlessly drops into deterministic heuristic reasoning. Recovery never stops, even if the LLM goes completely offline.
> 
> On top of that, financial operations require safety nets. Every AI decision is governed by **Deterministic Guardrails**:
> 1. The AI can never offer a discount above our hard policy cap.
> 2. The AI is strictly barred from sending informal WhatsApp or SMS nudges to B2B enterprise accounts.
> 3. An account can never receive infinite broken promises—a broken promise escalates straight to human review.
> 
> And as you can see in this modal, every single prompt input, reasoning step, guardrail check, and timestamp is permanently recorded in an immutable audit trail."

---

### ⏱️ 4:20 – 5:00 | Summary & Conclusion
**(Screen: Return to the Main Dashboard showing the updated recovered revenue figures)**

> "To wrap up: RecoverAI transforms revenue recovery from a reactive, messy headache into an autonomous, bounded operating system.
> 
> It takes you from a failed payment → deep root-cause diagnosis → compliant omnichannel intervention → to recovered recurring revenue.
> 
> It protects your cash flow, defends your customer relationships with smart downgrades and stopping rules, and maintains complete financial compliance every step of the way.
> 
> Thank you so much for watching!"
