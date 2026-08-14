from fpdf import FPDF

# ==========================================
# AI AUTOMATION AUDITOR - PDF GENERATOR
# ==========================================

# دالة لتنظيف النصوص وتكسير الكلمات الطويلة جداً
def clean_text(text):
    if not isinstance(text, str):
        text = str(text)
        
    # 1. استبدال الرموز غير المدعومة
    text = text.replace("→", "->").replace("—", "-").replace("‘", "'").replace("’", "'").replace("“", '"').replace("”", '"')
    
    # 2. تكسير الكلمات الطويلة جداً (زي الـ Tokens والروابط) عشان الـ PDF ميضربش
    words = text.split(" ")
    safe_words = []
    for w in words:
        if len(w) > 75:
            # لو الكلمة أطول من 75 حرف، نقسمها أجزاء ونحط بينها مسافة
            chunked = " ".join([w[i:i+75] for i in range(0, len(w), 75)])
            safe_words.append(chunked)
        else:
            safe_words.append(w)
            
    return " ".join(safe_words)

class PDF(FPDF):
    def header(self):
        # الخط ولون أخضر احترافي للهيدر (مع تظبيط النزول لسطر جديد)
        self.set_font("helvetica", "B", 18)
        self.set_text_color(33, 163, 102)
        self.cell(0, 10, "AI Automation Audit Report", border=False, align="C", ln=True)
        self.ln(10)

    def footer(self):
        # رقم الصفحة في الأسفل
        self.set_y(-15)
        self.set_font("helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")

def generate_pdf_report(workflow_name, overall_score, savings, issues, recommendations):
    pdf = PDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # ==========================================
    # 1. EXECUTIVE SUMMARY
    # ==========================================
    pdf.set_font("helvetica", "B", 14)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, clean_text("1. Executive Summary"), ln=True)
    
    pdf.set_font("helvetica", "", 12)
    pdf.cell(0, 8, clean_text(f"Workflow Name: {workflow_name}"), ln=True)
    pdf.cell(0, 8, clean_text(f"Overall Health Score: {overall_score}/100"), ln=True)
    pdf.ln(5)

    # ==========================================
    # 2. AI OPTIMIZATION & SAVINGS
    # ==========================================
    pdf.set_font("helvetica", "B", 14)
    pdf.cell(0, 10, clean_text("2. AI Cost Optimization"), ln=True)
    pdf.set_font("helvetica", "", 12)
    
    pdf.cell(0, 8, clean_text(f"Current AI Calls per execution: {savings.get('current_ai_calls', 0)}"), ln=True)
    pdf.cell(0, 8, clean_text(f"Optimized AI Calls per execution: {savings.get('optimized_ai_calls', 0)}"), ln=True)
    
    # لون أخضر للفلوس
    pdf.set_text_color(33, 163, 102)
    pdf.cell(0, 8, clean_text(f"Estimated Monthly Savings: ${savings.get('estimated_savings', 0):.2f}"), ln=True)
    pdf.cell(0, 8, clean_text(f"Potential Cost Reduction: {savings.get('savings_percentage', 0):.1f}%"), ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(5)

    # ==========================================
    # 3. DETECTED ISSUES
    # ==========================================
    pdf.set_font("helvetica", "B", 14)
    pdf.cell(0, 10, clean_text(f"3. Detected Issues ({len(issues)})"), ln=True)
    
    if not issues:
        pdf.set_font("helvetica", "", 11)
        pdf.cell(0, 8, clean_text("No major issues detected. Great job!"), ln=True)
    else:
        for idx, issue in enumerate(issues, 1):
            pdf.set_font("helvetica", "B", 11)
            
            # لون أحمر لو المشكلة Critical، وبرتقالي لو Warning
            if issue['severity'] == 'critical':
                pdf.set_text_color(200, 0, 0)
            else:
                pdf.set_text_color(220, 100, 0)
            
            pdf.cell(0, 8, clean_text(f"{idx}. [{issue['severity'].upper()}] {issue['title']}"), ln=True)
            
            pdf.set_text_color(0, 0, 0)
            pdf.set_font("helvetica", "", 11)
            pdf.set_x(10) # ضمان بداية السطر من اليسار
            pdf.multi_cell(0, 6, clean_text(f"{issue['description']}"))
            pdf.ln(3)
    
    pdf.ln(5)

    # ==========================================
    # 4. SMART RECOMMENDATIONS
    # ==========================================
    pdf.set_font("helvetica", "B", 14)
    pdf.cell(0, 10, clean_text(f"4. Smart Recommendations ({len(recommendations)})"), ln=True)
    
    if not recommendations:
        pdf.set_font("helvetica", "", 11)
        pdf.cell(0, 8, clean_text("No specific recommendations at this time."), ln=True)
    else:
        for idx, rec in enumerate(recommendations, 1):
            pdf.set_font("helvetica", "B", 11)
            
            # لون أزرق للحلول
            pdf.set_text_color(0, 102, 204)
            pdf.cell(0, 8, clean_text(f"{idx}. {rec['title']}"), ln=True)
            
            pdf.set_text_color(0, 0, 0)
            pdf.set_font("helvetica", "", 11)
            pdf.set_x(10)
            pdf.multi_cell(0, 6, clean_text(f"Action: {rec['recommendation']}"))
            
            pdf.set_font("helvetica", "I", 11)
            pdf.set_x(10)
            pdf.multi_cell(0, 6, clean_text(f"Impact: {rec['impact']}"))
            pdf.ln(4)

    return bytes(pdf.output())