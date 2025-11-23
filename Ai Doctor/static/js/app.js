// AI Healthcare Assistant - Frontend JavaScript

let currentSection = 'welcome';
let sessionInitialized = false;
let recognition = null;
let isListening = false;

// Determine base URL based on how the page is accessed
const baseURL = window.location.protocol === 'file:' ? 'http://localhost:5000' : '';

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    showSection('welcome');

    // Attach event listener to Download PDF Report button
    const downloadBtn = document.getElementById('downloadReportBtn');
    if (downloadBtn) {
        downloadBtn.addEventListener('click', () => {
            const symptomsInput = document.getElementById('symptomsInput').value.trim();
            if (!symptomsInput) {
                alert('Please enter symptoms before downloading the report.');
                return;
            }
            downloadPdfReport(symptomsInput);
        });
    }

    const downloadDocBtn = document.getElementById('downloadDocReportBtn');
    if (downloadDocBtn) {
        downloadDocBtn.addEventListener('click', () => {
            const symptomsInput = document.getElementById('symptomsInput').value.trim();
            if (!symptomsInput) {
                alert('Please enter symptoms before downloading the report.');
                return;
            }
            downloadDocReport(symptomsInput);
        });
    }
});

// Add new function to download PDF report
async function downloadPdfReport(symptoms) {
    try {
        const response = await fetch(`${baseURL}/api/generate_report`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ symptoms: symptoms })
        });

        if (!response.ok) {
            const errorData = await response.json();
            alert('Error: ' + errorData.error);
            return;
        }

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'medical_diagnosis_report.pdf';
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);
    } catch (err) {
        alert('Failed to download PDF report: ' + err);
    }
}

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    showSection('welcome');
});

// Section navigation
function showSection(sectionName) {
    // Hide all sections
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });

    // Show selected section
    document.getElementById(sectionName).classList.add('active');
    currentSection = sectionName;

    // Update navbar active state
    document.querySelectorAll('.navbar-nav .nav-link').forEach(link => {
        link.classList.remove('active');
    });

    const activeLink = document.querySelector(`[onclick="showSection('${sectionName}')"]`);
    if (activeLink) {
        activeLink.classList.add('active');
    }
}

// Initialize session
async function initializeSession() {
    // Check if running from file:// protocol
    if (window.location.protocol === 'file:') {
        showAlert('Please run the Flask server first: python app.py, then access http://localhost:5000', 'warning');
        return;
    }

    try {
        const response = await fetch(`${baseURL}/api/initialize`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }

        const data = await response.json();

        if (data.success) {
            sessionInitialized = true;
            showSection('diagnosis');
            showAlert('Session initialized successfully!', 'success');
        } else {
            showAlert('Failed to initialize session: ' + data.error, 'danger');
        }
    } catch (error) {
        showAlert('Error initializing session: ' + error.message, 'danger');
    }
}

// Run diagnosis
async function runDiagnosis() {
    if (!sessionInitialized) {
        showAlert('Please initialize session first!', 'warning');
        return;
    }

    const symptomsInput = document.getElementById('symptomsInput').value.trim();
    const fileInput = document.getElementById('medicalReport');
    const hasUploadedFile = fileInput.files && fileInput.files.length > 0;

    // Process uploaded image if available
    const extractedText = await processUploadedFile();

    // Combine manual input with extracted text
    let combinedInput = symptomsInput;
    if (extractedText) {
        combinedInput = symptomsInput ? `${symptomsInput}\n\nMedical Report Text:\n${extractedText}` : extractedText;
    }

    // Allow proceeding if there's either symptoms input or an uploaded file
    if (!combinedInput.trim() && !hasUploadedFile) {
        showAlert('Please describe your symptoms or upload a medical report!', 'warning');
        return;
    }

    // If only file uploaded but no text extracted, provide a default message
    if (!combinedInput.trim() && hasUploadedFile) {
        combinedInput = 'Please analyze this medical report image for symptoms and diagnosis.';
    }

    // Show loading
    const diagnoseBtn = document.getElementById('diagnoseBtn');
    const originalText = diagnoseBtn.innerHTML;
    diagnoseBtn.innerHTML = '<span class="loading"></span> Analyzing...';
    diagnoseBtn.disabled = true;

    try {
        const response = await fetch(`${baseURL}/api/diagnose`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ symptoms: combinedInput })
        });

        const data = await response.json();

        if (data.success) {
            displayResults(data, extractedText);
            document.getElementById('results').style.display = 'block';
            showAlert('Analysis completed successfully!', 'success');
        } else {
            showAlert('Diagnosis failed: ' + data.error, 'danger');
        }
    } catch (error) {
        showAlert('Error running diagnosis: ' + error.message, 'danger');
    } finally {
        // Restore button
        diagnoseBtn.innerHTML = originalText;
        diagnoseBtn.disabled = false;
    }
}

// Display diagnosis results
function displayResults(data, extractedText = null) {
    const resultsContent = document.getElementById('resultsContent');
    resultsContent.innerHTML = '';

    // Extracted text from image
    if (extractedText) {
        resultsContent.innerHTML += `
            <div class="mb-4">
                <h5><i class="fas fa-file-alt"></i> Extracted Text from Medical Report:</h5>
                <div class="alert alert-info">
                    <pre class="mb-0" style="white-space: pre-wrap; font-family: monospace;">${extractedText}</pre>
                </div>
            </div>
        `;
    }

    // Symptoms detected
    if (data.symptoms && data.symptoms.length > 0) {
        resultsContent.innerHTML += `
            <div class="mb-4">
                <h5><i class="fas fa-list-ul"></i> Symptoms Detected:</h5>
                <p class="text-muted">${data.symptoms.join(', ')}</p>
            </div>
        `;
    }

    // Predictions
    if (data.predictions && data.predictions.length > 0) {
        resultsContent.innerHTML += '<h5><i class="fas fa-chart-bar"></i> Predicted Conditions:</h5>';

        data.predictions.slice(0, 5).forEach((pred, index) => {
            const confidenceClass = getConfidenceClass(pred.probability);
            const confidencePercent = (pred.probability * 100).toFixed(1);

            resultsContent.innerHTML += `
                <div class="prediction-card mb-3">
                    <div class="d-flex justify-content-between align-items-center">
                        <div>
                            <h6 class="mb-1">${index + 1}. ${pred.disease}</h6>
                            <small>Severity: ${pred.severity || 'Unknown'}</small>
                        </div>
                        <div class="text-end">
                            <div class="confidence-${confidenceClass}">${confidencePercent}%</div>
                            <small>Confidence</small>
                        </div>
                    </div>
                </div>
            `;
        });
    }

    // Recommendations
    if (data.recommendations) {
        const rec = data.recommendations;

        resultsContent.innerHTML += `
            <div class="recommendation-card">
                <h5><i class="fas fa-clipboard-check"></i> Recommendations:</h5>
                <div class="mt-3">
                    <strong>Urgency:</strong> <span class="badge bg-${getUrgencyColor(rec.urgency)}">${rec.urgency}</span><br>
                    <strong>Action:</strong> ${rec.action || 'N/A'}<br>
                    ${rec.immediate_steps ? '<strong>Immediate Steps:</strong><br>' + rec.immediate_steps.map(step => '• ' + step).join('<br>') : ''}
                </div>
            </div>
        `;

        // Load doctors if diagnosis available
        if (data.predictions && data.predictions.length > 0) {
            loadDoctors(data.predictions[0].disease, rec.urgency);
        }
    }

    // Raw response (for debugging)
    if (data.response) {
        resultsContent.innerHTML += `
            <div class="mt-4">
                <details>
                    <summary class="text-muted">Full Analysis Details</summary>
                    <pre class="mt-2 p-3 bg-light rounded">${data.response}</pre>
                </details>
            </div>
        `;
    }
}

// Load recommended doctors
async function loadDoctors(disease, urgency) {
    try {
        const response = await fetch(`http://localhost:5000/api/doctors?disease=${encodeURIComponent(disease)}&urgency=${urgency}`);
        const data = await response.json();

        if (data.success && data.recommended_doctors) {
            displayDoctors(data.recommended_doctors);
        }
    } catch (error) {
        console.error('Error loading doctors:', error);
    }
}

// Display doctors
function displayDoctors(doctors) {
    const doctorsList = document.getElementById('doctorsList');

    if (!doctors || doctors.length === 0) {
        doctorsList.innerHTML = '<p class="text-muted">No doctors available for this condition.</p>';
        return;
    }

    doctorsList.innerHTML = '<h5><i class="fas fa-user-md"></i> Recommended Doctors:</h5>';

    doctors.forEach((doctor, index) => {
        doctorsList.innerHTML += `
            <div class="doctor-card">
                <div class="d-flex justify-content-between align-items-start">
                    <div>
                        <h6>${doctor.doctor_name}</h6>
                        <p class="mb-1"><strong>Specialty:</strong> ${doctor.specialty}</p>
                        <p class="mb-1"><strong>Experience:</strong> ${doctor.experience}</p>
                        <p class="mb-1"><strong>Hospital:</strong> ${doctor.hospital_name}</p>
                        <p class="mb-1"><strong>Location:</strong> ${doctor.location}</p>
                        <p class="mb-1"><strong>Rating:</strong> ${doctor.rating}/5.0 ⭐</p>
                        <p class="mb-1"><strong>Fee:</strong> ${doctor.consultation_fee}</p>
                        <p class="mb-1"><strong>Next Available:</strong> ${doctor.next_available}</p>
                        <p class="mb-0"><strong>Available Days:</strong> ${doctor.available_days}</p>
                    </div>
                    <button class="btn btn-primary btn-sm" onclick="scheduleAppointment(${index + 1})">
                        <i class="fas fa-calendar-plus"></i> Schedule
                    </button>
                </div>
            </div>
        `;
    });
}

// Schedule appointment
async function scheduleAppointment(doctorId) {
    try {
        const response = await fetch(`${baseURL}/api/appointment`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                doctor_id: doctorId,
                preferred_date: null
            })
        });

        const data = await response.json();

        if (data.success) {
            showAlert('Appointment scheduled successfully!', 'success');
            // Show appointment details in a modal or new section
            console.log('Appointment details:', data);
        } else {
            showAlert('Failed to schedule appointment: ' + data.message, 'danger');
        }
    } catch (error) {
        showAlert('Error scheduling appointment: ' + error.message, 'danger');
    }
}

// Learn from confirmed case
async function learnFromCase() {
    const symptoms = document.getElementById('learnSymptoms').value.trim();
    const disease = document.getElementById('learnDisease').value.trim();

    if (!symptoms || !disease) {
        showAlert('Please provide both symptoms and confirmed disease!', 'warning');
        return;
    }

    const symptomsList = symptoms.split(',').map(s => s.trim().toLowerCase().replace(/\s+/g, '_'));

    try {
        const response = await fetch(`${baseURL}/api/learn`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                symptoms: symptomsList,
                disease: disease
            })
        });

        const data = await response.json();

        if (data.success) {
            showAlert('Thank you! The AI has learned from this case.', 'success');
            // Clear form
            document.getElementById('learnSymptoms').value = '';
            document.getElementById('learnDisease').value = '';
        } else {
            showAlert('Failed to learn from case: ' + data.error, 'danger');
        }
    } catch (error) {
        showAlert('Error learning from case: ' + error.message, 'danger');
    }
}

// Utility functions
function getConfidenceClass(probability) {
    if (probability > 0.7) return 'high';
    if (probability > 0.4) return 'medium';
    return 'low';
}

function getUrgencyColor(urgency) {
    const colors = {
        'CRITICAL': 'danger',
        'HIGH': 'warning',
        'MODERATE': 'info',
        'LOW': 'success'
    };
    return colors[urgency] || 'secondary';
}

function showAlert(message, type) {
    // Remove existing alerts
    const existingAlerts = document.querySelectorAll('.alert');
    existingAlerts.forEach(alert => alert.remove());

    // Create new alert
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    document.body.appendChild(alertDiv);

    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

// Voice input functionality
function startVoiceInput() {
    const voiceBtn = document.getElementById('voiceBtn');
    const symptomsInput = document.getElementById('symptomsInput');

    // Check if browser supports speech recognition
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
        showAlert('Voice input is not supported in this browser. Please use Chrome, Edge, or Safari.', 'warning');
        return;
    }

    // Initialize speech recognition
    if (!recognition) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = false;
        recognition.lang = 'en-US'; // Can be made configurable

        recognition.onstart = function() {
            isListening = true;
            voiceBtn.classList.add('btn-danger');
            voiceBtn.innerHTML = '<i class="fas fa-stop"></i>';
            voiceBtn.title = 'Stop listening';
            showAlert('Listening... Speak your symptoms now.', 'info');
        };

        recognition.onresult = function(event) {
            const transcript = event.results[0][0].transcript;
            const currentText = symptomsInput.value.trim();
            const newText = currentText ? currentText + ' ' + transcript : transcript;
            symptomsInput.value = newText;
            showAlert('Voice input added successfully!', 'success');
        };

        recognition.onerror = function(event) {
            showAlert('Voice recognition error: ' + event.error, 'danger');
        };

        recognition.onend = function() {
            isListening = false;
            voiceBtn.classList.remove('btn-danger');
            voiceBtn.innerHTML = '<i class="fas fa-microphone"></i>';
            voiceBtn.title = 'Speak your symptoms';
        };
    }

    if (isListening) {
        recognition.stop();
    } else {
        recognition.start();
    }
}

// Image upload functionality
function handleFileSelect(event) {
    const file = event.target.files[0];
    if (!file) return;

    // Validate file type
    const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'application/pdf'];
    if (!allowedTypes.includes(file.type)) {
        showAlert('Please select a valid image file (JPEG, PNG, GIF) or PDF.', 'danger');
        return;
    }

    // Validate file size (max 10MB)
    const maxSize = 10 * 1024 * 1024; // 10MB
    if (file.size > maxSize) {
        showAlert('File size must be less than 10MB.', 'danger');
        return;
    }

    // Show preview for images
    if (file.type.startsWith('image/')) {
        const reader = new FileReader();
        reader.onload = function(e) {
            document.getElementById('previewImg').src = e.target.result;
            document.getElementById('imagePreview').style.display = 'block';
        };
        reader.readAsDataURL(file);
    } else {
        // For PDFs, show a placeholder
        document.getElementById('previewImg').src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgZmlsbD0iI2Y4ZjlmOSI+PC9yZWN0Pjx0ZXh0IHg9IjUwJSIgeT0iNTAlIiBmb250LWZhbWlseT0iQXJpYWwiIGZvbnQtc2l6ZT0iMTQiIGZpbGw9IiM2NjYiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGR5PSIuM2VtIj5QREYgRG9jdW1lbnQ8L3RleHQ+PC9zdmc+';
        document.getElementById('imagePreview').style.display = 'block';
    }

    showAlert('File selected successfully. It will be processed during diagnosis.', 'success');
}

// Process uploaded image/report
async function processUploadedFile() {
    const fileInput = document.getElementById('medicalReport');
    const file = fileInput.files[0];

    if (!file) return null;

    try {
        document.getElementById('processingStatus').style.display = 'block';

        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${baseURL}/api/process_image`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.success) {
            showAlert('Medical report processed successfully!', 'success');
            return data.extracted_text;
        } else {
            showAlert('Failed to process medical report: ' + data.error, 'danger');
            return null;
        }
    } catch (error) {
        showAlert('Error processing medical report: ' + error.message, 'danger');
        return null;
    } finally {
        document.getElementById('processingStatus').style.display = 'none';
    }
}

// Keyboard shortcuts
document.addEventListener('keydown', function(event) {
    // Ctrl/Cmd + Enter to run diagnosis
    if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
        if (currentSection === 'diagnosis') {
            runDiagnosis();
        }
    }

    // Escape to go back to welcome
    if (event.key === 'Escape') {
        showSection('welcome');
    }
});
