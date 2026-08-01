import io
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_pdf_invoice(bill_data):
    """Generate professional PDF invoice binary stream."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Heading1'],
        fontSize=22,
        textColor=colors.HexColor('#0f172a'),
        alignment=0,
        spaceAfter=12
    )
    story.append(Paragraph("🏥 HOSPITAL PATIENT ANALYTICS SYSTEM", title_style))
    story.append(Paragraph("<b>OFFICIAL INVOICE & RECEIPT</b>", styles['Heading2']))
    story.append(Spacer(1, 15))

    # Patient & Bill Meta Information
    meta_text = f"""
    <b>Bill ID:</b> #{bill_data.get('bill_id', 'N/A')}<br/>
    <b>Date:</b> {bill_data.get('bill_date', 'N/A')}<br/>
    <b>Patient Name:</b> {bill_data.get('patient_name', 'N/A')} ({bill_data.get('patient_code', 'N/A')})<br/>
    <b>Doctor:</b> {bill_data.get('doctor_name', 'N/A')}<br/>
    <b>Insurance Provider:</b> {bill_data.get('insurance_provider', 'N/A')}
    """
    story.append(Paragraph(meta_text, styles['Normal']))
    story.append(Spacer(1, 20))

    # Itemized Table
    table_data = [
        ['Description', 'Amount ($)'],
        ['Consultation Fee', f"${bill_data.get('consultation_fee', 0):,.2f}"],
        ['Room & Bed Charges', f"${bill_data.get('room_charges', 0):,.2f}"],
        ['Pharmacy & Medicines', f"${bill_data.get('medicine_charges', 0):,.2f}"],
        ['Laboratory Tests', f"${bill_data.get('lab_charges', 0):,.2f}"],
        ['Operation / Surgical Charges', f"${bill_data.get('operation_charges', 0):,.2f}"],
        ['Subtotal', f"${bill_data.get('total_amount', 0):,.2f}"],
        ['Discount', f"-${bill_data.get('discount_amount', 0):,.2f}"],
        ['Insurance Coverage', f"-${bill_data.get('insurance_coverage', 0):,.2f}"],
        ['NET AMOUNT PAYABLE', f"${bill_data.get('net_payable', 0):,.2f}"]
    ]

    t = Table(table_data, colWidths=[350, 180])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e293b')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#e2e8f0')),
    ]))
    story.append(t)
    story.append(Spacer(1, 30))
    story.append(Paragraph("Thank you for trusting our healthcare services.", styles['Italic']))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def generate_pdf_report(title, summary_df, metrics_dict):
    """Generate executive analytical PDF report."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph(f"🏥 Executive Report: {title}", styles['Heading1']))
    story.append(Spacer(1, 10))

    # Metrics Summary
    metrics_text = "<b>Executive Key Metrics Summary:</b><br/>"
    for k, v in metrics_dict.items():
        metrics_text += f"• <b>{k}:</b> {v}<br/>"
    story.append(Paragraph(metrics_text, styles['Normal']))
    story.append(Spacer(1, 15))

    # Convert DataFrame to Table
    if not summary_df.empty:
        col_names = list(summary_df.columns[:5]) # limit to first 5 cols for page width
        table_content = [col_names]
        for _, row in summary_df.head(20).iterrows():
            table_content.append([str(row[c]) for c in col_names])

        t = Table(table_content)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0f172a')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.gray)
        ]))
        story.append(t)

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def export_to_excel(sheets_dict):
    """Generate multi-tab Excel file in memory."""
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        for sheet_name, df in sheets_dict.items():
            df.to_excel(writer, sheet_name=sheet_name[:31], index=False)
    output.seek(0)
    return output.getvalue()

def export_to_csv(df):
    """Convert dataframe to CSV string bytes."""
    return df.to_csv(index=False).encode('utf-8')
