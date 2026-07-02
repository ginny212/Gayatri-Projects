from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import os

def create_resume(output_filename="Gayatri_Kamdar_Resume.pdf"):
    # Page setup - 12pt top/bottom, 20pt left/right margins to maximize printable height
    margin_lr = 20
    margin_tb = 12
    doc = SimpleDocTemplate(
        output_filename,
        pagesize=A4,
        leftMargin=margin_lr,
        rightMargin=margin_lr,
        topMargin=margin_tb,
        bottomMargin=margin_tb
    )
    
    story = []
    
    # Styles Setup
    styles = getSampleStyleSheet()
    
    # Custom Color Palette (ATS-friendly, professional Navy & Charcoal)
    PRIMARY_COLOR = colors.HexColor("#1A365D")
    TEXT_COLOR = colors.HexColor("#2D3748")
    
    # Modify/Add Styles with highly readable, standard font sizes
    styles.add(ParagraphStyle(
        name='ResumeName',
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        alignment=1, # Centered
        textColor=PRIMARY_COLOR,
        spaceAfter=2
    ))
    
    styles.add(ParagraphStyle(
        name='ResumeSubtitle',
        fontName='Helvetica',
        fontSize=11,
        leading=14,
        alignment=1,
        textColor=TEXT_COLOR,
        spaceAfter=3
    ))
    
    styles.add(ParagraphStyle(
        name='ContactInfo',
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        alignment=1,
        textColor=TEXT_COLOR,
        spaceAfter=7
    ))
    
    styles.add(ParagraphStyle(
        name='SectionHeader',
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=PRIMARY_COLOR,
        spaceBefore=4,
        spaceAfter=0.5,
        keepWithNext=True
    ))
    
    styles.add(ParagraphStyle(
        name='JobTitle',
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=13,
        textColor=TEXT_COLOR,
        keepWithNext=True
    ))
    
    styles.add(ParagraphStyle(
        name='JobMeta',
        fontName='Helvetica-Oblique',
        fontSize=9,
        leading=13,
        alignment=2, # Right aligned
        textColor=TEXT_COLOR
    ))
    
    styles.add(ParagraphStyle(
        name='BulletText',
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=TEXT_COLOR,
        leftIndent=10,
        firstLineIndent=-10,
        spaceAfter=0.8
    ))
    
    styles.add(ParagraphStyle(
        name='Body',
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=TEXT_COLOR,
        spaceAfter=0.8
    ))

    # Helper function for Section Dividers
    def add_section_header(title):
        story.append(Paragraph(title.upper(), styles['SectionHeader']))
        story.append(HRFlowable(width="100%", thickness=0.8, color=PRIMARY_COLOR, spaceBefore=0.2, spaceAfter=3.2))

    # Helper function for dual-column alignment (Title on left, Date/Location on right) using Table for perfect alignment
    def add_item_heading(left_text, right_text):
        data = [[Paragraph(left_text, styles['JobTitle']), Paragraph(right_text, styles['JobMeta'])]]
        # Total printable width on A4 with 20 margin is 555.27 (595.27 - 40)
        t = Table(data, colWidths=[430, 125.27])
        t.setStyle(TableStyle([
            ('ALIGN', (0,0), (0,0), 'LEFT'),
            ('ALIGN', (1,0), (1,0), 'RIGHT'),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('LEFTPADDING', (0,0), (-1,-1), 0),
            ('RIGHTPADDING', (0,0), (-1,-1), 0),
            ('BOTTOMPADDING', (0,0), (-1,-1), 0),
            ('TOPPADDING', (0,0), (-1,-1), 0),
        ]))
        story.append(t)
        story.append(Spacer(1, 0.5))

    # ==========================================
    # HEADER SECTION
    # ==========================================
    story.append(Paragraph("GAYATRI KAMDAR", styles['ResumeName']))
    
    contact_text = "+91-9766838744 &nbsp;|&nbsp; gayatrimkamdar@gmail.com &nbsp;|&nbsp; https://www.linkedin.com/in/gayatri-kamdar-gk/"
    story.append(Paragraph(contact_text, styles['ContactInfo']))
    
    # ==========================================
    # PROFILE SECTION
    # ==========================================
    add_section_header("Profile")
    profile_p = ("Product-minded operator with experience across analytics, market research, and business strategy. "
                 "Led the end-to-end development of an AI-powered roommate compatibility platform, from user research "
                 "and data collection to product design and deployment. Brings a combination of analytical rigor, "
                 "ownership, and execution, with experience solving unstructured problems and driving initiatives independently.")
    story.append(Paragraph(profile_p, styles['Body']))
    story.append(Spacer(1, 1.2))

    # ==========================================
    # SKILLS SECTION
    # ==========================================
    add_section_header("Skills")
    skills_data = [
        "<b>Analytics & Technical:</b> Python, SQL, Power BI, Advanced Excel, Data Analytics, Dashboard Development, Data Visualization",
        "<b>Business & Strategy:</b> Business Analysis, Market Research, Competitive Intelligence, Growth Analysis, Data Storytelling",
        "<b>Core Strengths:</b> Ownership, Structured Thinking, Execution, Adaptability, Communication, Cross-Functional Collaboration"
    ]
    for skill in skills_data:
        story.append(Paragraph(f"&bull; {skill}", styles['BulletText']))
    story.append(Spacer(1, 1.2))

    # ==========================================
    # VENTURE & PRODUCT EXPERIENCE
    # ==========================================
    add_section_header("Venture & Product Experience")
    
    title_str = "<b>AI-Powered Roommate Compatibility Platform</b> -- <i>Independent Product Initiative</i>"
    date_str = "2026 &ndash; Present"
    add_item_heading(title_str, date_str)
    
    venture_bullets = [
        "Designed and developed an end-to-end roommate compatibility platform addressing compatibility challenges in shared housing.",
        "Built a personality prediction framework leveraging NLP techniques to generate compatibility insights from user-generated descriptions.",
        "Developed a hybrid recommendation engine combining structured attributes, behavioral patterns, and personality signals.",
        "Led the complete product lifecycle including problem identification, research design, data collection, feature prioritization, model development, testing, and deployment.",
        "Designed the platform with potential applications in co-living, student housing, rental marketplaces, and community-building ecosystems."
    ]
    for bullet in venture_bullets:
        story.append(Paragraph(f"&bull; {bullet}", styles['BulletText']))
    story.append(Spacer(1, 1.2))

    # ==========================================
    # PROFESSIONAL EXPERIENCE & INTERNSHIPS
    # ==========================================
    add_section_header("Professional Experience & Internships")
    
    # Current Job
    add_item_heading("<b>Expansion Strategist</b> -- scale100x.ai", "Jun 2025 &ndash; Present")
    expansion_bullets = [
        "Develop and execute strategic market expansion plans, utilizing data analytics to identify high-potential growth segments.",
        "Collaborate closely with cross-functional leadership to support business design, improve resource allocation, and execute launch workflows."
    ]
    for bullet in expansion_bullets:
        story.append(Paragraph(f"&bull; {bullet}", styles['BulletText']))
    story.append(Spacer(1, 0.8))
    
    # Internship 1
    add_item_heading("<b>Data Analytics Intern</b> -- Indhaan", "Jan 2025 &ndash; May 2025")
    indhaan_bullets = [
        "Built 3 financial models analyzing debt scenarios, reducing repayment time by 18% and interest cost by 12%.",
        "Generated financial insights to improve personalized recommendations and optimize decision efficiency.",
        "Developed user segmentation model using 4 financial variables, improving recommendation accuracy by 30%."
    ]
    for bullet in indhaan_bullets:
        story.append(Paragraph(f"&bull; {bullet}", styles['BulletText']))
    story.append(Spacer(1, 0.8))
        
    # Internship 2
    add_item_heading("<b>Market Research Intern</b> -- HRAnezi, Mumbai", "May 2024 &ndash; Jul 2024")
    hra_bullets = [
        "Worked closely with the Business Development (BD) team to support brand growth.",
        "Conducted brand analysis of 7 competitors, covering positioning, messaging, pricing models, and service differentiation.",
        "Handled large-scale Excel data (&gt;10,000 rows) with dedicated cleaning and organization."
    ]
    for bullet in hra_bullets:
        story.append(Paragraph(f"&bull; {bullet}", styles['BulletText']))
    story.append(Spacer(1, 0.8))

    # Internship 3
    add_item_heading("<b>Market Research Intern</b> -- Salesera", "Jan 2024 &ndash; May 2024")
    salesera_bullets = [
        "Automated Python data extraction & cleaning for lead analysis, cutting processing time by 50% and achieving 95%+ accuracy.",
        "Identified growth opportunities from analyzed data, generating 50-100+ high-potential leads."
    ]
    for bullet in salesera_bullets:
        story.append(Paragraph(f"&bull; {bullet}", styles['BulletText']))
    story.append(Spacer(1, 1.2))

    # ==========================================
    # TECHNICAL PROJECTS
    # ==========================================
    add_section_header("Technical Projects")
    projects = [
        "<b>Tesla Stock Prediction:</b> Time-series forecasting with Facebook Prophet, achieving ~15% lower MAE/RMSE on historical data.",
        "<b>Electronic Sales & Brand Performance Dashboard (Tableau):</b> Built real-time dashboards to track sales trends, performance metrics, and support data-driven business decisions.",
        "<b>Wine Data Analysis (Excel):</b> Automated spreadsheets improving data management, validation rules, and entry accuracy.",
        "<b>Roommate Matching System:</b> Built a matching system using K-means + BERT analyzing lifestyle, personality, academics, and finance metrics."
    ]
    for project in projects:
        story.append(Paragraph(f"&bull; {project}", styles['BulletText']))
    story.append(Spacer(1, 1.2))

    # ==========================================
    # EDUCATION
    # ==========================================
    add_section_header("Education")
    
    add_item_heading("<b>B.Sc. Data Science & Business Analytics</b> -- HSNC University Mumbai (CGPA: 7.7/10)", "2022 &ndash; 2025")
    story.append(Paragraph("&bull; Science Honours Program", styles['BulletText']))
    story.append(Spacer(1, 0.5))
    
    story.append(Paragraph("<b>Senior Secondary (Class XII)</b> -- Kesharbai Lahoti Mahavidyalaya (89%)", styles['Body']))
    
    # Using 'Secondary' instead of 'Higher Secondary' per standard Indian certificate definitions
    story.append(Paragraph("<b>Secondary (Class X ICSE)</b> -- Tomoae Primary English Medium School (77.7%)", styles['Body']))
    story.append(Spacer(1, 1.2))

    # ==========================================
    # CERTIFICATIONS & EXTRA CURRICULAR
    # ==========================================
    add_section_header("Certifications & Extra Curricular")
    
    certs = [
        "<b>British Airways Data Science (Forage):</b> Python sentiment & exploratory analysis of airline reviews.",
        "<b>Certified Data Scientist (Udemy Bootcamp):</b> ML, cross-validation, hyperparameter tuning, data cleaning.",
        "<b>IBM AI Engineering Professional Certificate:</b> Deploying and scaling ML/deep learning models (TensorFlow, PyTorch, Spark).",
        "<b>Extra Curricular:</b> Women's Cricket Team All-rounder (HSNC University), Diploma in Interior Design, Guitar performances."
    ]
    for cert in certs:
        story.append(Paragraph(f"&bull; {cert}", styles['BulletText']))

    # Build PDF
    doc.build(story)

if __name__ == "__main__":
    create_resume()
