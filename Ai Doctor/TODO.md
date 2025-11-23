# TODO List for PDF Medical Report Generation

## 1. Dependency Addition
- Add `reportlab` to `requirements.txt` for PDF generation.

## 2. PDF Generation Utility
- Create a utility function (in `src/utils.py` or new `src/pdf_report.py`) to generate a PDF report.
- PDF should include:
  - Title and date/time
  - Patient symptoms
  - Predicted diseases with confidence and severity
  - Recommendations
  - Appointment recommendations (doctor info)
  - Medical disclaimers

## 3. API Endpoint
- Add a new Flask API endpoint `/api/generate_report` in `app.py`.
- Endpoint accepts symptoms input.
- Runs diagnosis using `HealthcareAgent`.
- Uses PDF utility to create PDF report.
- Returns PDF as downloadable file response.

## 4. Testing
- Test PDF generation correctness.
- Test downloadable file response.
- Check formatting and completeness of the report.

## 5. Documentation
- Update README.md or relevant docs about the new PDF report feature.

---

Next Steps:
- Update requirements.txt
- Implement PDF generation utility
- Add API endpoint in app.py
- Perform thorough testing and validation
