"""
Generate the ClimateShield AI Project Portfolio PDF.
Follows the 1M1B "Project to Portfolio" structure used in the internship submission guide.
Run: python generate_portfolio.py
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem,
    Table, TableStyle, HRFlowable, PageBreak, KeepTogether
)
from reportlab.pdfgen import canvas
import os

# ===== Configuration =====
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT = os.path.join(BASE_DIR, "ClimateShield_AI_Project_Portfolio.pdf")

TEAL = colors.HexColor("#00A896")
DARK = colors.HexColor("#0F172A")
SLATE = colors.HexColor("#475569")
LIGHT = colors.HexColor("#F1F5F9")

LIVE_URL = "https://climateshield-ai-5d4fvdbanefeatq9oxvmer.streamlit.app/"
GITHUB_URL = "https://github.com/mohit20678/ClimateShield-AI"

# ===== Styles =====
styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    "TitleCS", parent=styles["Title"], fontName="Helvetica-Bold",
    fontSize=24, leading=28, textColor=DARK, spaceAfter=4
)
subtitle_style = ParagraphStyle(
    "SubCS", parent=styles["Normal"], fontName="Helvetica-Bold",
    fontSize=11, leading=15, textColor=TEAL, spaceAfter=10
)
meta_style = ParagraphStyle(
    "MetaCS", parent=styles["Normal"], fontName="Helvetica",
    fontSize=9.5, leading=14, textColor=SLATE
)
h1_style = ParagraphStyle(
    "H1CS", parent=styles["Heading1"], fontName="Helvetica-Bold",
    fontSize=14, leading=18, textColor=TEAL, spaceBefore=12, spaceAfter=6
)
h2_style = ParagraphStyle(
    "H2CS", parent=styles["Heading2"], fontName="Helvetica-Bold",
    fontSize=11, leading=14, textColor=DARK, spaceBefore=8, spaceAfter=4
)
body_style = ParagraphStyle(
    "BodyCS", parent=styles["Normal"], fontName="Helvetica",
    fontSize=9.5, leading=14, alignment=TA_JUSTIFY, textColor=DARK, spaceAfter=6
)
bullet_style = ParagraphStyle(
    "BulletCS", parent=body_style, fontSize=9.3, leading=13, alignment=0
)
note_style = ParagraphStyle(
    "NoteCS", parent=body_style, fontSize=9, leading=13,
    textColor=SLATE, borderPadding=6, backColor=LIGHT,
    borderColor=TEAL, borderWidth=0.8, spaceBefore=6, spaceAfter=6
)
link_style = ParagraphStyle(
    "LinkCS", parent=body_style, fontSize=9, leading=13,
    textColor=TEAL, spaceAfter=4
)
center_style = ParagraphStyle(
    "CenterCS", parent=body_style, alignment=TA_CENTER, fontSize=9, textColor=SLATE
)


def bullets(items):
    return ListFlowable(
        [ListItem(Paragraph(t, bullet_style), leftIndent=10, value="•") for t in items],
        bulletType="bullet", start="•", leftIndent=12, bulletFontSize=8
    )


def header_footer(canvas_obj, doc):
    canvas_obj.saveState()
    w, h = A4
    # Top band
    canvas_obj.setFillColor(DARK)
    canvas_obj.rect(0, h - 16 * mm, w, 16 * mm, fill=1, stroke=0)
    canvas_obj.setFillColor(colors.white)
    canvas_obj.setFont("Helvetica-Bold", 10)
    canvas_obj.drawString(18 * mm, h - 10 * mm, "CLIMATESHIELD AI  |  CARBON CRUNCHERS")
    canvas_obj.setFont("Helvetica", 8)
    canvas_obj.drawRightString(w - 18 * mm, h - 10 * mm, "1M1B Innovation Journey — Project to Portfolio")
    # Footer
    canvas_obj.setStrokeColor(TEAL)
    canvas_obj.setLineWidth(0.6)
    canvas_obj.line(18 * mm, 14 * mm, w - 18 * mm, 14 * mm)
    canvas_obj.setFillColor(SLATE)
    canvas_obj.setFont("Helvetica", 8)
    canvas_obj.drawString(18 * mm, 9 * mm, "AI/ML Internship Project 2026")
    canvas_obj.drawRightString(w - 18 * mm, 9 * mm, "Page %d" % doc.page)
    canvas_obj.restoreState()


def build():
    doc = SimpleDocTemplate(
        OUTPUT, pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=22 * mm, bottomMargin=18 * mm,
        title="ClimateShield AI - Project Portfolio",
        author="Carbon Crunchers"
    )

    S = []

    # ========== PAGE 1 : HEADER + PROBLEM STATEMENT ==========
    S.append(Paragraph("CLIMATESHIELD AI", title_style))
    S.append(Paragraph(
        "AI-POWERED CLIMATE RISK PREDICTION AND SUPPLY CHAIN EARLY WARNING SYSTEM",
        subtitle_style
    ))
    S.append(Paragraph("Project Portfolio &nbsp;•&nbsp; 1M1B Innovation Journey: Project to Portfolio", meta_style))
    S.append(Spacer(1, 4))

    meta = Table([
        [Paragraph("<b>Team Name:</b> Carbon Crunchers", meta_style),
         Paragraph("<b>Team Members:</b><br/>1. Mohit Yogesh Hedau<br/>2. Pranavi Udatha", meta_style)],
        [Paragraph("<b>Project Tagline:</b> ClimateShield.AI &ndash; &ldquo;Smarter Risk Prediction.&rdquo;", meta_style),
         Paragraph("<b>Live Application:</b><br/><font color='#00A896'>%s</font>" % LIVE_URL, meta_style)],
    ], colWidths=[85 * mm, 89 * mm])
    meta.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ("BOX", (0, 0), (-1, -1), 0.6, TEAL),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#E2E8F0")),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    S.append(meta)

    S.append(Paragraph("1. PROBLEM STATEMENT", h1_style))
    S.append(Paragraph(
        "Global supply chains are increasingly exposed to climate-related disruptions. Floods, cyclones, "
        "heatwaves, changing rainfall patterns and rising temperatures create uncertainty in production, "
        "transportation and inventory planning. Most organisations still respond to such events only after "
        "disruption occurs, which increases cost and reduces resilience.", body_style))
    S.append(Paragraph("<b>Who is affected?</b>", h2_style))
    S.append(bullets([
        "Supply chain managers and logistics operators",
        "Retail, manufacturing and e-commerce businesses",
        "Suppliers and transportation partners",
        "Consumers and the wider environment"
    ]))
    S.append(Paragraph("<b>Why does it matter?</b>", h2_style))
    S.append(Paragraph(
        "Climate-related disruption can interrupt production, delay deliveries and create avoidable "
        "inventory shortages or surplus. Early, data-driven warnings allow businesses to prepare "
        "contingency plans instead of reacting after damage is done.", body_style))
    S.append(Paragraph("<b>Real-world relevance:</b>", h2_style))
    S.append(Paragraph(
        "Recent years have shown how extreme weather events can halt transportation routes, damage "
        "supplier facilities and destabilise supply networks. These examples highlight the need for "
        "accessible climate-risk prediction tools.", body_style))
    S.append(Paragraph("<b>Our motivation:</b>", h2_style))
    S.append(Paragraph(
        "We wanted to explore how machine learning can turn environmental data into practical early "
        "warnings, helping smaller teams and students understand climate risk in a clear, interactive way.", body_style))

    S.append(PageBreak())

    # ========== PAGE 2 : INSIGHTS + SOLUTION ==========
    S.append(Paragraph("2. INSIGHTS &amp; RESEARCH", h1_style))
    S.append(bullets([
        "Climate risk depends on multiple environmental signals, not a single measurement.",
        "Season and geographic region strongly influence climate-related supply chain risk.",
        "Humidity and temperature are key indicators of extreme weather conditions.",
        "Risk classification into Low, Medium and High levels is easy to interpret and act upon.",
        "Probability estimates help users understand the confidence behind a prediction.",
        "Interactive dashboards make machine-learning output accessible to non-technical users."
    ]))
    S.append(Paragraph("<b>Key insight:</b>", h2_style))
    S.append(Paragraph(
        "Effective early warning requires combining several environmental indicators into one "
        "interpretable risk signal that decision-makers can act on quickly.", body_style))
    S.append(Paragraph("<b>Data used:</b>", h2_style))
    S.append(Paragraph(
        "We used a synthetic dataset named <i>climate_risk_dataset.csv</i> containing 5,000 demonstration "
        "records. The application uses fields such as Temperature, Humidity, Rainfall, CO2 Level, Wind "
        "Speed, Season and Region to demonstrate climate risk prediction.", body_style))

    S.append(Paragraph("3. AI-ENABLED SOLUTION &ndash; CLIMATESHIELD AI", h1_style))
    S.append(Paragraph(
        "ClimateShield AI is an interactive machine-learning prototype that predicts climate risk levels "
        "and presents them through a live web dashboard. It is built around a trained Random Forest "
        "classifier that analyses seven environmental inputs.", body_style))
    S.append(Paragraph("<b>Main features:</b>", h2_style))
    S.append(bullets([
        "<b>Live Risk Prediction:</b> enter environmental values and receive an instant Low / Medium / High risk classification with probabilities.",
        "<b>Risk Gauge &amp; Probability Distribution:</b> interactive visualisations show how confident the model is.",
        "<b>Model Performance Dashboard:</b> feature importance, confusion matrix and classification report.",
        "<b>Data Explorer:</b> browse the synthetic dataset and its statistics.",
        "<b>Team &amp; About section:</b> clear documentation of roles, methods and limitations."
    ]))
    S.append(Paragraph("<b>How the analysis works:</b>", h2_style))
    S.append(bullets([
        "The application accepts seven environmental parameters from the user.",
        "Categorical inputs (Season, Region) are label-encoded and all features are standardised.",
        "A trained 150-tree Random Forest classifier evaluates the pattern.",
        "The model outputs a probability distribution across three risk classes.",
        "The highest-probability class becomes the predicted risk level, shown with an explanation."
    ]))
    S.append(Paragraph(
        "<b>Important clarification:</b> The current prototype uses <b>synthetic demonstration data</b>. "
        "The model has been trained and tested only on this synthetic dataset. We do not claim real-world "
        "validation, measured carbon-emission savings or verified impact. The application demonstrates the "
        "machine-learning pipeline and interface only.", note_style))

    S.append(PageBreak())

    # ========== PAGE 3 : PROTOTYPE / DEMONSTRATION ==========
    S.append(Paragraph("4. PROTOTYPE / DEMONSTRATION", h1_style))
    S.append(Paragraph(
        "We developed an interactive web application using Streamlit and deployed it online so that it "
        "can be opened directly in a browser.", body_style))
    S.append(Paragraph("<b>Live Prototype:</b>", h2_style))
    S.append(Paragraph("<font color='#00A896'>%s</font>" % LIVE_URL, link_style))
    S.append(Paragraph("<b>GitHub Repository:</b>", h2_style))
    S.append(Paragraph("<font color='#00A896'>%s</font>" % GITHUB_URL, link_style))
    S.append(Paragraph("<b>Prototype workflow:</b>", h2_style))
    S.append(bullets([
        "Open the ClimateShield AI application using the live link.",
        "Navigate to the Live Prediction page from the sidebar.",
        "Adjust the temperature, humidity, rainfall, CO2, wind speed, season and region inputs.",
        "Click &lsquo;Predict Climate Risk&rsquo; to see the risk level and probability distribution.",
        "Visit Model Performance to view feature importance and evaluation results.",
        "Visit Features &amp; Data to explore the synthetic dataset and documentation."
    ]))
    S.append(Paragraph("<b>Prototype screenshots:</b>", h2_style))
    S.append(Paragraph(
        "Screenshots of the main sections (Home, Live Prediction, Model Performance, Features, Team) "
        "are included in the submission package and the GitHub repository.", body_style))
    S.append(Paragraph("<b>Testing approach:</b>", h2_style))
    S.append(Paragraph(
        "We checked that the application loads the synthetic dataset, accepts all seven inputs, returns "
        "a valid risk classification with probabilities, and displays charts correctly. The prediction "
        "flow was tested end-to-end, and every page was verified to run without errors. The prototype was "
        "deployed online for browser access.", body_style))
    S.append(Paragraph(
        "Observed prototype result: the Random Forest model achieved <b>85.10% accuracy on the held-out "
        "synthetic test set</b>. This figure applies only to the synthetic data used in this prototype.", note_style))

    S.append(PageBreak())

    # ========== PAGE 4 : IMPACT & IMPLEMENTATION ==========
    S.append(Paragraph("5. IMPACT &amp; IMPLEMENTATION", h1_style))
    S.append(Paragraph("<b>Expected impact:</b>", h2_style))
    S.append(Paragraph(
        "ClimateShield AI aims to support better climate-risk awareness by helping users:", body_style))
    S.append(bullets([
        "Understand how environmental conditions combine into an overall risk level.",
        "Receive early warnings before potential supply chain disruption.",
        "Interpret model confidence through probability estimates.",
        "Explore which climate factors influence risk most strongly.",
        "Build awareness of climate-resilient supply chain planning."
    ]))
    S.append(Paragraph("<b>Connection to Sustainable Development Goals:</b>", h2_style))
    S.append(bullets([
        "<b>SDG 13 &ndash; Climate Action:</b> supports climate-risk awareness and early warning for climate-related events.",
        "<b>SDG 12 &ndash; Responsible Consumption and Production:</b> encourages more resilient and better-planned supply chain decisions."
    ]))
    S.append(Paragraph("<b>Current prototype results and limitations:</b>", h2_style))
    S.append(Paragraph(
        "The prototype demonstrates synthetic data generation, model training, risk classification, "
        "probability estimates and interactive visualisation. These are prototype capabilities only. "
        "We have not measured actual disruption avoidance, financial savings or carbon-emission "
        "reductions. Such outcomes would require real-world data and formal validation.", body_style))
    S.append(Paragraph("<b>Challenges and learning:</b>", h2_style))
    S.append(bullets([
        "Understanding how to generate a realistic synthetic climate dataset.",
        "Selecting meaningful environmental features for risk prediction.",
        "Preprocessing categorical variables and scaling numerical features.",
        "Building an interpretable dashboard for a machine-learning model.",
        "Testing the prediction flow and deploying the app for online access."
    ]))
    S.append(Paragraph(
        "Through this project, our team gained practical experience in Python, machine learning, data "
        "handling, visualisation, web application development, teamwork and sustainability-focused "
        "problem solving.", body_style))

    S.append(PageBreak())

    # ========== PAGE 5 : WHAT'S NEXT + TECHNOLOGIES ==========
    S.append(Paragraph("6. WHAT&rsquo;S NEXT?", h1_style))
    S.append(Paragraph("We plan to improve ClimateShield AI through the following future developments:", body_style))
    S.append(bullets([
        "Train and validate the model using real-world climate and supply chain datasets.",
        "Add time-series modelling to capture seasonal and long-term climate patterns.",
        "Expand the feature set with flood, cyclone and heatwave indicators.",
        "Introduce user accounts and saved prediction history.",
        "Add real-time data integration through weather APIs.",
        "Evaluate measurable outcomes such as avoided disruptions and improved planning efficiency."
    ]))
    S.append(Paragraph("<b>Support required:</b>", h2_style))
    S.append(Paragraph(
        "Mentorship and expert guidance to improve the project, enhance its accuracy, and move towards "
        "real-world implementation.", body_style))
    S.append(Paragraph("<b>Long-term vision:</b>", h2_style))
    S.append(Paragraph(
        "Our vision is to develop ClimateShield AI into a practical decision-support platform that helps "
        "organisations anticipate climate-related supply chain risks, act earlier, and build more "
        "resilient and sustainable operations.", body_style))

    S.append(Paragraph("7. TECHNOLOGIES AND AI TOOLS USED", h1_style))
    S.append(Paragraph("<b>Development technologies:</b>", h2_style))
    tech = Table([
        ["Technology", "Purpose"],
        ["Python", "Main programming language"],
        ["scikit-learn", "Random Forest machine-learning model"],
        ["Pandas / NumPy", "Dataset handling and preprocessing"],
        ["Streamlit", "Framework used to host the interactive web application"],
        ["Plotly", "Interactive charts and gauges"],
        ["joblib", "Saving and loading the trained model"]
    ], colWidths=[55 * mm, 119 * mm])
    tech.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TEAL),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    S.append(tech)
    S.append(Spacer(1, 6))

    S.append(Paragraph("<b>AI assistance and productivity tools:</b>", h2_style))
    S.append(Paragraph("<b>Gemini</b>", bullet_style))
    S.append(bullets([
        "Used for brainstorming and refining the project concept.",
        "Helped clarify machine-learning concepts and data-preprocessing steps.",
        "Assisted with debugging guidance and improving documentation."
    ]))
    S.append(Paragraph("<b>Claude</b>", bullet_style))
    S.append(bullets([
        "Used for structuring and refining project documentation and reports.",
        "Helped improve the clarity of technical explanations and submission material."
    ]))
    S.append(Paragraph(
        "<b>Important distinction:</b> Gemini and Claude were used strictly as <b>development-support "
        "tools</b>. The website was designed and built <b>manually by the team</b>; Streamlit was used "
        "only as a framework to host the application. The deployed application does <b>not</b> use Gemini, "
        "Claude or any other external generative-AI service to generate predictions. All predictions are "
        "produced by the locally trained Random Forest model.", note_style))

    S.append(Paragraph("8. PROJECT LINKS", h1_style))
    links = Table([
        [Paragraph("<b>Project Name</b>", meta_style), Paragraph("ClimateShield AI", meta_style)],
        [Paragraph("<b>Team</b>", meta_style), Paragraph("Carbon Crunchers", meta_style)],
        [Paragraph("<b>Live Application</b>", meta_style), Paragraph("<font color='#00A896'>%s</font>" % LIVE_URL, meta_style)],
        [Paragraph("<b>GitHub Repository</b>", meta_style), Paragraph("<font color='#00A896'>%s</font>" % GITHUB_URL, meta_style)],
    ], colWidths=[45 * mm, 129 * mm])
    links.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.6, TEAL),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#E2E8F0")),
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F1F5F9")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    S.append(links)

    doc.build(S, onFirstPage=header_footer, onLaterPages=header_footer)
    print("PDF generated:", OUTPUT)
    print("Size:", os.path.getsize(OUTPUT), "bytes")


if __name__ == "__main__":
    build()
