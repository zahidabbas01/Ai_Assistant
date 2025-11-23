from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from datetime import datetime
import io

def generate_pdf_report(symptoms, predictions, recommendations, appointment_recs):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=72,leftMargin=72,
                            topMargin=72,bottomMargin=18)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='CenterTitle', alignment=TA_CENTER, fontSize=16, spaceAfter=14))
    styles.add(ParagraphStyle(name='Justify', alignment=TA_JUSTIFY, fontSize=10))
    story = []

    # Title
    story.append(Paragraph("AI Healthcare Assistant - Medical Diagnosis Report", styles['CenterTitle']))
    story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    story.append(Spacer(1, 12))

    # Symptoms section
    story.append(Paragraph("Reported Symptoms:", styles['Heading3']))
    if symptoms:
        symptom_text = ', '.join(symptoms)
    else:
        symptom_text = 'No symptoms reported.'
    story.append(Paragraph(symptom_text, styles['Normal']))
    story.append(Spacer(1, 12))

    # Predictions section
    story.append(Paragraph("Predicted Conditions:", styles['Heading3']))
    if predictions:
        data = [['#', 'Condition', 'Confidence', 'Severity', 'Description']]
        for i, pred in enumerate(predictions[:10], 1):
            condition = pred.get('disease', 'Unknown')
            confidence = f"{pred.get('probability', 0) * 100:.1f}%"
            severity = pred.get('severity', 'Unknown').capitalize()
            description = pred.get('description', '')
            data.append([str(i), condition, confidence, severity, description])
        table = Table(data, colWidths=[30, 120, 80, 70, 180])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.grey),
            ('TEXTCOLOR',(0,0),(-1,0),colors.whitesmoke),
            ('ALIGN',(0,0),(-1,-1),'LEFT'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,0), 12),
            ('BACKGROUND',(0,1),(-1,-1),colors.beige),
            ('GRID', (0,0), (-1,-1), 1, colors.black),
        ]))
        story.append(table)
    else:
        story.append(Paragraph("No predicted conditions available.", styles['Normal']))
    story.append(Spacer(1, 12))

    # Recommendations section
    story.append(Paragraph("Recommendations:", styles['Heading3']))
    if recommendations:
        rec_text = ''
        for key, value in recommendations.items():
            rec_text += f"<b>{key.capitalize()}:</b> {value}<br/>"
        story.append(Paragraph(rec_text, styles['Normal']))
    else:
        story.append(Paragraph("No recommendations available.", styles['Normal']))
    story.append(Spacer(1, 12))

    # Appointment recommendations section
    story.append(Paragraph("Appointment Recommendations:", styles['Heading3']))
    if appointment_recs and appointment_recs.get('success') and appointment_recs.get('recommended_doctors'):
        data = [['Doctor Name', 'Specialty', 'Experience', 'Rating', 'Hospital', 'Fee', 'Next Available']]
        for doc in appointment_recs['recommended_doctors'][:5]:
            data.append([
                doc.get('doctor_name', 'N/A'),
                doc.get('specialty', 'N/A'),
                str(doc.get('experience', 'N/A')),
                str(doc.get('rating', 'N/A')),
                doc.get('hospital_name', 'N/A'),
                str(doc.get('consultation_fee', 'N/A')),
                doc.get('next_available', 'N/A')
            ])
        table = Table(data, colWidths=[100, 70, 70, 50, 100, 50, 80])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.grey),
            ('TEXTCOLOR',(0,0),(-1,0),colors.whitesmoke),
            ('ALIGN',(0,0),(-1,-1),'LEFT'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,0), 12),
            ('BACKGROUND',(0,1),(-1,-1),colors.lightgrey),
            ('GRID', (0,0), (-1,-1), 1, colors.black),
        ]))
        story.append(table)
    else:
        story.append(Paragraph("No appointment recommendations available.", styles['Normal']))
    story.append(Spacer(1, 24))

    # Disclaimer
    story.append(Paragraph("IMPORTANT DISCLAIMER:", styles['Heading3']))
    disclaimer_text = ("This is an AI-generated medical diagnosis report for informational purposes only. "
                       "Always consult qualified healthcare professionals for proper diagnosis and treatment. "
                       "Do not use this report as a substitute for professional medical advice.")
    story.append(Paragraph(disclaimer_text, styles['Justify']))

    doc.build(story)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf
