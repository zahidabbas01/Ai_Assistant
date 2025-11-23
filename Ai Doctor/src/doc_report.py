from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from datetime import datetime
import io

def generate_doc_report(symptoms, predictions, recommendations, appointment_recs):
    document = Document()

    # Title
    title = document.add_heading('AI Healthcare Assistant - Medical Diagnosis Report', level=1)
    title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    # Date
    date_paragraph = document.add_paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    date_paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    document.add_paragraph()

    # Symptoms section
    document.add_heading('Reported Symptoms:', level=2)
    if symptoms:
        symptom_text = ', '.join(symptoms)
    else:
        symptom_text = 'No symptoms reported.'
    document.add_paragraph(symptom_text)
    document.add_paragraph()

    # Predictions section
    document.add_heading('Predicted Conditions:', level=2)
    if predictions:
        table = document.add_table(rows=1, cols=5)
        hdr_cells = table.rows[0].cells
        hdr_cells[0].text = '#'
        hdr_cells[1].text = 'Condition'
        hdr_cells[2].text = 'Confidence'
        hdr_cells[3].text = 'Severity'
        hdr_cells[4].text = 'Description'

        for i, pred in enumerate(predictions[:10], 1):
            row_cells = table.add_row().cells
            row_cells[0].text = str(i)
            row_cells[1].text = pred.get('disease', 'Unknown')
            row_cells[2].text = f"{pred.get('probability', 0) * 100:.1f}%"
            row_cells[3].text = pred.get('severity', 'Unknown').capitalize()
            row_cells[4].text = pred.get('description', '')
    else:
        document.add_paragraph('No predicted conditions available.')
    document.add_paragraph()

    # Recommendations section
    document.add_heading('Recommendations:', level=2)
    if recommendations:
        for key, value in recommendations.items():
            p = document.add_paragraph()
            p.add_run(f"{key.capitalize()}: ").bold = True
            p.add_run(str(value))
    else:
        document.add_paragraph('No recommendations available.')
    document.add_paragraph()

    # Appointment recommendations section
    document.add_heading('Appointment Recommendations:', level=2)
    if appointment_recs and appointment_recs.get('success') and appointment_recs.get('recommended_doctors'):
        table = document.add_table(rows=1, cols=7)
        hdr_cells = table.rows[0].cells
        hdr_cells[0].text = 'Doctor Name'
        hdr_cells[1].text = 'Specialty'
        hdr_cells[2].text = 'Experience'
        hdr_cells[3].text = 'Rating'
        hdr_cells[4].text = 'Hospital'
        hdr_cells[5].text = 'Fee'
        hdr_cells[6].text = 'Next Available'

        for doc in appointment_recs['recommended_doctors'][:5]:
            row_cells = table.add_row().cells
            row_cells[0].text = str(doc.get('doctor_name', 'N/A'))
            row_cells[1].text = str(doc.get('specialty', 'N/A'))
            row_cells[2].text = str(doc.get('experience', 'N/A'))
            row_cells[3].text = str(doc.get('rating', 'N/A'))
            row_cells[4].text = str(doc.get('hospital_name', 'N/A'))
            row_cells[5].text = str(doc.get('consultation_fee', 'N/A'))
            row_cells[6].text = str(doc.get('next_available', 'N/A'))
    else:
        document.add_paragraph('No appointment recommendations available.')
    document.add_paragraph()

    # Disclaimer
    document.add_heading('IMPORTANT DISCLAIMER:', level=2)
    disclaimer_text = (
        "This is an AI-generated medical diagnosis report for informational purposes only. "
        "Always consult qualified healthcare professionals for proper diagnosis and treatment. "
        "Do not use this report as a substitute for professional medical advice."
    )
    p = document.add_paragraph(disclaimer_text)
    p.alignment = WD_PARAGRAPH_ALIGNMENT.JUSTIFY

    # Save DOCX to bytes
    f = io.BytesIO()
    document.save(f)
    docx_data = f.getvalue()
    f.close()

    return docx_data
