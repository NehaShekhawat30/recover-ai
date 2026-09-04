import collections.abc
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

# Initialize presentation
prs = Presentation()
# Set slide dimensions to 16:9
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

blank_slide_layout = prs.slide_layouts[6]

# Theme Colors
BG_COLOR = RGBColor(10, 15, 30)
TEXT_WHITE = RGBColor(255, 255, 255)
TEXT_GRAY = RGBColor(180, 180, 190)
ACCENT_BLUE = RGBColor(70, 100, 255)
ACCENT_PURPLE = RGBColor(120, 80, 240)
SUCCESS_GREEN = RGBColor(50, 200, 100)
FAIL_RED = RGBColor(255, 80, 80)
WARN_ORANGE = RGBColor(255, 150, 50)

FONT_NAME = "Segoe UI" # Modern sans-serif universally available on Windows

def set_slide_background(slide):
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = BG_COLOR

def add_text(slide, text, left, top, width, height, font_size, color=TEXT_WHITE, bold=False, align=PP_ALIGN.LEFT, font_name=FONT_NAME):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    p.text = text
    p.font.name = font_name
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    return txBox

def add_shape(slide, shape_type, left, top, width, height, fill_color, line_color=None):
    shape = slide.shapes.add_shape(shape_type, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(1.5)
    else:
        shape.line.fill.background()
    return shape

# --- SLIDE 1: REVENUE IS LEAKING ---
slide1 = prs.slides.add_slide(blank_slide_layout)
set_slide_background(slide1)

# Main heading
add_text(slide1, "Revenue doesn't disappear all at once.", Inches(1), Inches(0.8), Inches(11), Inches(1), 48, TEXT_WHITE, True)

# Supporting statement
add_text(slide1, "A payment fails.\nA checkout is abandoned.\nAn invoice goes overdue.", Inches(1), Inches(1.8), Inches(5), Inches(1.5), 24, TEXT_GRAY)

# Top: REVENUE AT RISK
add_text(slide1, "REVENUE AT RISK", Inches(7.5), Inches(1), Inches(3), Inches(0.5), 18, ACCENT_BLUE, True, PP_ALIGN.CENTER)

# 4 branches
items = ["PAYMENT FAILURE", "CHECKOUT ABANDONMENT", "SUBSCRIPTION FAILURE", "OVERDUE RECEIVABLE"]
for i, item in enumerate(items):
    add_shape(slide1, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.5), Inches(1.8 + i * 0.8), Inches(4), Inches(0.5), RGBColor(20, 25, 45), ACCENT_BLUE)
    add_text(slide1, item, Inches(7.5), Inches(1.85 + i * 0.8), Inches(4), Inches(0.5), 14, TEXT_WHITE, False, PP_ALIGN.CENTER)

# Lost Revenue
add_text(slide1, "LOST REVENUE", Inches(7.5), Inches(5.2), Inches(4), Inches(0.5), 24, FAIL_RED, True, PP_ALIGN.CENTER)

# AI REVENUE RECOVERY AGENT
add_shape(slide1, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1), Inches(4), Inches(5), Inches(1.2), ACCENT_BLUE)
add_text(slide1, "AI REVENUE RECOVERY AGENT", Inches(1), Inches(4.2), Inches(5), Inches(0.5), 24, TEXT_WHITE, True, PP_ALIGN.CENTER)
add_text(slide1, "DETECT  →  DIAGNOSE  →  INTERVENE  →  RECOVER", Inches(1), Inches(4.7), Inches(5), Inches(0.5), 14, TEXT_WHITE, True, PP_ALIGN.CENTER)

# Key statement at bottom
add_text(slide1, "Find the leak. Choose the intervention. Recover the money.", Inches(1), Inches(6.5), Inches(11.33), Inches(0.5), 20, TEXT_GRAY, False, PP_ALIGN.CENTER)


# --- SLIDE 2: THE RECOVERY ENGINE ---
slide2 = prs.slides.add_slide(blank_slide_layout)
set_slide_background(slide2)

add_text(slide2, "From revenue risk → recovered revenue", Inches(1), Inches(0.5), Inches(11), Inches(1), 40, TEXT_WHITE, True)
add_text(slide2, "One bounded, auditable recovery workflow.", Inches(1), Inches(1.2), Inches(11), Inches(0.5), 20, TEXT_GRAY)

# Architecture pipeline (horizontal)
steps = ["01\nDETECT", "02\nDIAGNOSE", "03\nDECIDE", "04\nCOMPLIANCE", "05\nACT", "06\nTRACK"]
colors = [RGBColor(30,35,55), RGBColor(30,35,55), RGBColor(30,35,55), ACCENT_PURPLE, RGBColor(30,35,55), RGBColor(30,35,55)]
for i, step in enumerate(steps):
    left = Inches(1 + i * 1.9)
    top = Inches(2)
    add_shape(slide2, MSO_SHAPE.ROUNDED_RECTANGLE, left, top, Inches(1.6), Inches(1), colors[i])
    add_text(slide2, step, left, top + Inches(0.2), Inches(1.6), Inches(0.6), 14, TEXT_WHITE, True, PP_ALIGN.CENTER)
    if i < 5:
        add_text(slide2, "→", left + Inches(1.5), top + Inches(0.25), Inches(0.5), Inches(0.5), 24, TEXT_GRAY, True, PP_ALIGN.CENTER)

add_text(slide2, "Identify\nrisk", Inches(1), Inches(3.1), Inches(1.6), Inches(0.5), 12, TEXT_GRAY, False, PP_ALIGN.CENTER)
add_text(slide2, "Understand\nfailure", Inches(2.9), Inches(3.1), Inches(1.6), Inches(0.5), 12, TEXT_GRAY, False, PP_ALIGN.CENTER)
add_text(slide2, "Select\nintervention", Inches(4.8), Inches(3.1), Inches(1.6), Inches(0.5), 12, TEXT_GRAY, False, PP_ALIGN.CENTER)
add_text(slide2, "Validate\npolicy", Inches(6.7), Inches(3.1), Inches(1.6), Inches(0.5), 12, TEXT_WHITE, True, PP_ALIGN.CENTER)
add_text(slide2, "Execute\naction", Inches(8.6), Inches(3.1), Inches(1.6), Inches(0.5), 12, TEXT_GRAY, False, PP_ALIGN.CENTER)
add_text(slide2, "Measure\n& audit", Inches(10.5), Inches(3.1), Inches(1.6), Inches(0.5), 12, TEXT_GRAY, False, PP_ALIGN.CENTER)

# Branches after ACT
add_text(slide2, "↘", Inches(9.8), Inches(3.5), Inches(0.5), Inches(0.5), 20, TEXT_GRAY, True)
add_shape(slide2, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10), Inches(4), Inches(1.5), Inches(0.4), RGBColor(20, 25, 45), SUCCESS_GREEN)
add_text(slide2, "RECOVERED ✓", Inches(10), Inches(4.05), Inches(1.5), Inches(0.4), 11, SUCCESS_GREEN, True, PP_ALIGN.CENTER)

add_shape(slide2, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(11.6), Inches(4), Inches(1.5), Inches(0.4), RGBColor(20, 25, 45), FAIL_RED)
add_text(slide2, "STOP / ESCALATE", Inches(11.6), Inches(4.05), Inches(1.5), Inches(0.4), 11, FAIL_RED, True, PP_ALIGN.CENTER)


# Transaction Example
add_shape(slide2, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1), Inches(4.5), Inches(6.5), Inches(2.5), RGBColor(20, 25, 45))
add_text(slide2, "₹16,000 SUBSCRIPTION", Inches(1.2), Inches(4.7), Inches(6.1), Inches(0.4), 16, TEXT_WHITE, True)
add_text(slide2, "Failure: AFA / Mandate Restriction\n↓\nInitial Decision: AUTO-RETRY", Inches(1.2), Inches(5.1), Inches(3), Inches(0.8), 12, TEXT_GRAY)

add_shape(slide2, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.5), Inches(5), Inches(2.8), Inches(0.4), RGBColor(40, 30, 30), FAIL_RED)
add_text(slide2, "COMPLIANCE: BLOCKED", Inches(4.5), Inches(5.05), Inches(2.8), Inches(0.4), 11, FAIL_RED, True, PP_ALIGN.CENTER)
add_text(slide2, "↓", Inches(5.7), Inches(5.5), Inches(0.5), Inches(0.3), 16, TEXT_GRAY, True, PP_ALIGN.CENTER)
add_shape(slide2, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.5), Inches(6), Inches(2.8), Inches(0.4), RGBColor(30, 40, 30), SUCCESS_GREEN)
add_text(slide2, "ACTION: CUSTOMER APPROVAL", Inches(4.5), Inches(6.05), Inches(2.8), Inches(0.4), 11, SUCCESS_GREEN, True, PP_ALIGN.CENTER)

add_text(slide2, "AUTO-RETRY ❌  →  CUSTOMER APPROVAL ✓", Inches(1.2), Inches(6.5), Inches(6), Inches(0.4), 14, TEXT_WHITE, True)

# Audit visualization
add_shape(slide2, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8), Inches(4.8), Inches(4.5), Inches(2.2), RGBColor(15, 20, 35), TEXT_GRAY)
add_text(slide2, "AUDIT EVENT", Inches(8.2), Inches(5), Inches(4.1), Inches(0.3), 12, ACCENT_BLUE, True)
audit_json = '''{
  "payment": "SUB_001",
  "failure": "AFA_LIMIT",
  "decision": "RETRY",
  "compliance": "BLOCKED",
  "action": "CUSTOMER_APPROVAL"
}'''
add_text(slide2, audit_json, Inches(8.2), Inches(5.3), Inches(4.1), Inches(1.5), 11, TEXT_GRAY, font_name="Consolas")


# --- SLIDE 3: OMNICHANNEL WATERFALL & DOWNGRADE RETENTION ---
slide3 = prs.slides.add_slide(blank_slide_layout)
set_slide_background(slide3)

add_text(slide3, "Omnichannel Waterfall & Churn Defense", Inches(1), Inches(0.5), Inches(11), Inches(0.8), 38, TEXT_WHITE, True)
add_text(slide3, "Cost-bounded interventions with cultural localization and proactive plan downgrades.", Inches(1), Inches(1.2), Inches(11), Inches(0.5), 18, TEXT_GRAY)

# Left Column: Escalation Waterfall
add_shape(slide3, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1), Inches(1.8), Inches(5.6), Inches(5.0), RGBColor(18, 22, 38), ACCENT_BLUE)
add_text(slide3, "COST-BOUNDED ESCALATION WATERFALL", Inches(1.2), Inches(2.0), Inches(5.2), Inches(0.4), 14, ACCENT_BLUE, True)

waterfall_tiers = [
    ("Tier 1: Silent Smart Retry ($0.05)", "Retries at predicted optimal bank windows. Zero customer friction.", RGBColor(25, 30, 50)),
    ("Tier 2: WhatsApp & SMS Nudges ($0.15)", "Direct Razorpay UPI/card payment links dispatched via Twilio.", RGBColor(25, 30, 50)),
    ("Tier 3: Localized Hinglish Voice Script ($1.50)", "Contextual Hinglish phone script for Indian B2C before human handoff.", RGBColor(35, 30, 45)),
    ("Tier 4: Enterprise AM Escalation ($5.00)", "Dedicated Account Manager handoff for high-value B2B accounts.", RGBColor(25, 30, 50)),
]

for idx, (title, desc, fill_c) in enumerate(waterfall_tiers):
    top_pos = Inches(2.5 + idx * 1.0)
    border_c = WARN_ORANGE if idx == 2 else None
    add_shape(slide3, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), top_pos, Inches(5.2), Inches(0.85), fill_c, border_c)
    add_text(slide3, title, Inches(1.35), top_pos + Inches(0.08), Inches(4.9), Inches(0.35), 12, TEXT_WHITE, True)
    add_text(slide3, desc, Inches(1.35), top_pos + Inches(0.4), Inches(4.9), Inches(0.4), 10, TEXT_GRAY, False)

# Right Column: Downgrade Mechanism
add_shape(slide3, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.9), Inches(1.8), Inches(5.5), Inches(5.0), RGBColor(18, 22, 38), SUCCESS_GREEN)
add_text(slide3, "CHURN DEFENSE: PLAN DOWNGRADE OPTIONS", Inches(7.1), Inches(2.0), Inches(5.1), Inches(0.4), 14, SUCCESS_GREEN, True)

# Proactive Downgrade Card
add_shape(slide3, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.1), Inches(2.5), Inches(5.1), Inches(1.8), RGBColor(22, 32, 40), SUCCESS_GREEN)
add_text(slide3, "01 — PROACTIVE DOWNGRADE OFFER (Phase B/C)", Inches(7.25), Inches(2.6), Inches(4.8), Inches(0.3), 12, SUCCESS_GREEN, True)
add_text(slide3, "Trigger: B2C customer on Pro tier with Insufficient Funds.", Inches(7.25), Inches(2.95), Inches(4.8), Inches(0.3), 11, TEXT_WHITE, False)
add_text(slide3, "Action: Instead of aggressive retries, the AI offers a cheaper tier:\n\"Switch to our Basic plan: https://rzp.io/downgrade\"", Inches(7.25), Inches(3.3), Inches(4.8), Inches(0.8), 10, TEXT_GRAY, False)

# Reactive Downgrade Card
add_shape(slide3, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.1), Inches(4.5), Inches(5.1), Inches(1.8), RGBColor(22, 32, 40), ACCENT_PURPLE)
add_text(slide3, "02 — REACTIVE NEGOTIATION (Two-Way Sentiment)", Inches(7.25), Inches(4.6), Inches(4.8), Inches(0.3), 12, ACCENT_PURPLE, True)
add_text(slide3, "Trigger: Customer replies \"Too expensive\" or \"Can't afford it\".", Inches(7.25), Inches(4.95), Inches(4.8), Inches(0.3), 11, TEXT_WHITE, False)
add_text(slide3, "Action: Sentiment analyzer detects hardship and auto-replies:\n\"We understand. Switch to our Basic plan: https://rzp.io/downgrade\"", Inches(7.25), Inches(5.3), Inches(4.8), Inches(0.8), 10, TEXT_GRAY, False)

# Bottom note
add_text(slide3, "Prioritizing long-term Customer LTV retention over short-term aggressive collection.", Inches(6.9), Inches(6.4), Inches(5.5), Inches(0.35), 11, TEXT_GRAY, False, PP_ALIGN.CENTER)


# --- SLIDE 4: LIVE DEMO TRANSITION ---
slide4 = prs.slides.add_slide(blank_slide_layout)
set_slide_background(slide4)

add_text(slide4, "Let's put it under pressure.", Inches(1), Inches(2.5), Inches(11.33), Inches(1), 48, TEXT_WHITE, True, PP_ALIGN.CENTER)
add_text(slide4, "A revenue-risk event comes in.\nLet's see what the agent does with it.", Inches(1), Inches(3.5), Inches(11.33), Inches(1), 20, TEXT_GRAY, False, PP_ALIGN.CENTER)

# Cinematic technical visualization
add_text(slide4, "REVENUE AT RISK  →  RECOVERY AGENT  →  DECISION  →  COMPLIANCE  →  ACTION  →  RECOVER / STOP", Inches(0.5), Inches(5), Inches(12.33), Inches(0.5), 14, ACCENT_BLUE, True, PP_ALIGN.CENTER)

add_text(slide4, "Detect → Diagnose → Decide → Comply → Act → Audit", Inches(1), Inches(6.5), Inches(11.33), Inches(0.5), 14, TEXT_GRAY, False, PP_ALIGN.CENTER)


# --- SLIDE 5: RECOVER SAFELY ---
slide5 = prs.slides.add_slide(blank_slide_layout)
set_slide_background(slide5)

add_text(slide5, "The agent must know when to stop.", Inches(0.5), Inches(0.5), Inches(11), Inches(0.8), 36, TEXT_WHITE, True)

# Incident
add_shape(slide5, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.5), Inches(3.5), Inches(3.5), RGBColor(25, 20, 20), FAIL_RED)
add_text(slide5, "2:00 AM", Inches(0.7), Inches(1.7), Inches(3.1), Inches(0.5), 24, FAIL_RED, True)
add_text(slide5, "Batch Simulation\n↓\nMemory Spike\n↓\nDuplicate Promises", Inches(0.7), Inches(2.3), Inches(3.1), Inches(1.2), 14, TEXT_GRAY)
add_text(slide5, "INFINITE PROMISE LOOP", Inches(0.7), Inches(3.7), Inches(3.1), Inches(0.4), 16, FAIL_RED, True)
add_text(slide5, "Promise → Broken → New Promise → Broken", Inches(0.7), Inches(4.2), Inches(3.1), Inches(0.6), 11, TEXT_GRAY)

# Root Cause
add_shape(slide5, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.2), Inches(1.5), Inches(4), Inches(3.5), RGBColor(20, 25, 35))
add_text(slide5, "WHY IT HAPPENED", Inches(4.4), Inches(1.7), Inches(3.6), Inches(0.4), 16, ACCENT_BLUE, True)
add_text(slide5, "The state machine did not treat:\nbroken_promise\nas a terminal escalation state.\n\nTherefore the recovery workflow could continue creating new promises.", Inches(4.4), Inches(2.3), Inches(3.6), Inches(2.5), 14, TEXT_GRAY)

# Guardrail
add_shape(slide5, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.4), Inches(1.5), Inches(4.5), Inches(3.5), RGBColor(20, 30, 25), SUCCESS_GREEN)
add_text(slide5, "TWO-LAYER STOPPING RULE", Inches(8.6), Inches(1.7), Inches(4.1), Inches(0.4), 16, SUCCESS_GREEN, True)
add_text(slide5, "01 — DATABASE GUARDRAIL", Inches(8.6), Inches(2.2), Inches(4.1), Inches(0.3), 12, TEXT_WHITE, True)
add_text(slide5, "Unique constraint on active pending promises.\nOne customer → one active promise", Inches(8.6), Inches(2.5), Inches(4.1), Inches(0.6), 11, TEXT_GRAY)
add_text(slide5, "02 — APPLICATION GUARDRAIL", Inches(8.6), Inches(3.2), Inches(4.1), Inches(0.3), 12, TEXT_WHITE, True)
add_text(slide5, "broken_promise → ESCALATE\nNo second promise.", Inches(8.6), Inches(3.5), Inches(4.1), Inches(0.5), 11, TEXT_GRAY)
add_text(slide5, "Promise → Broken → Escalate → STOP", Inches(8.6), Inches(4.3), Inches(4.1), Inches(0.4), 12, SUCCESS_GREEN, True)

# Metrics
add_shape(slide5, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(5.2), Inches(2.5), Inches(0.8), RGBColor(15, 20, 30))
add_text(slide5, "120", Inches(0.5), Inches(5.3), Inches(2.5), Inches(0.4), 24, TEXT_WHITE, True, PP_ALIGN.CENTER)
add_text(slide5, "Subscriptions", Inches(0.5), Inches(5.7), Inches(2.5), Inches(0.3), 12, TEXT_GRAY, False, PP_ALIGN.CENTER)

add_shape(slide5, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(3.2), Inches(5.2), Inches(2.5), Inches(0.8), RGBColor(15, 20, 30))
add_text(slide5, "45", Inches(3.2), Inches(5.3), Inches(2.5), Inches(0.4), 24, TEXT_WHITE, True, PP_ALIGN.CENTER)
add_text(slide5, "Checkout Cases", Inches(3.2), Inches(5.7), Inches(2.5), Inches(0.3), 12, TEXT_GRAY, False, PP_ALIGN.CENTER)

add_shape(slide5, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.9), Inches(5.2), Inches(2.5), Inches(0.8), RGBColor(15, 20, 30))
add_text(slide5, "30", Inches(5.9), Inches(5.3), Inches(2.5), Inches(0.4), 24, TEXT_WHITE, True, PP_ALIGN.CENTER)
add_text(slide5, "B2B Invoices", Inches(5.9), Inches(5.7), Inches(2.5), Inches(0.3), 12, TEXT_GRAY, False, PP_ALIGN.CENTER)

add_shape(slide5, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.6), Inches(5.2), Inches(4.3), Inches(0.8), RGBColor(15, 20, 30))
add_text(slide5, "< 5 SEC", Inches(8.6), Inches(5.3), Inches(4.3), Inches(0.4), 24, SUCCESS_GREEN, True, PP_ALIGN.CENTER)
add_text(slide5, "Synthetic batch processing", Inches(8.6), Inches(5.7), Inches(4.3), Inches(0.3), 12, TEXT_GRAY, False, PP_ALIGN.CENTER)

# Final closing statement
add_text(slide5, "Don't blindly retry payments. Recover them intelligently.", Inches(0.5), Inches(6.5), Inches(12.33), Inches(0.4), 24, TEXT_WHITE, True, PP_ALIGN.CENTER)
add_text(slide5, "Detect → Diagnose → Decide → Comply → Act → Audit", Inches(0.5), Inches(6.9), Inches(12.33), Inches(0.3), 14, TEXT_GRAY, False, PP_ALIGN.CENTER)

# Deployment Strip
add_text(slide5, "GitGuardian → Secret Rotated → Environment Variables → Render → PostgreSQL", Inches(0.5), Inches(7.2), Inches(12.33), Inches(0.2), 9, TEXT_GRAY, False, PP_ALIGN.CENTER)


prs.save("AI_Revenue_Recovery_Pitch.pptx")
print("Presentation saved as AI_Revenue_Recovery_Pitch.pptx")
