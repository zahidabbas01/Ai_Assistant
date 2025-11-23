# AI-Based Smart Healthcare Assistant

An intelligent healthcare assistant that uses multiple AI techniques to help diagnose diseases, provide recommendations, and schedule appointments.

## Features

### 1. **Intelligent Agent System**
- Acts as a smart agent taking symptoms as input and providing diagnosis and recommendations

### 2. **Natural Language Processing (NLP)**
- Interactive chatbot interface for natural conversation
- Symptom extraction from user input
- Context-aware responses

### 3. **Reasoning Under Uncertainty**
- Bayesian Network for probabilistic disease prediction
- Handles uncertainty in symptom-disease relationships
- Provides confidence scores for predictions

### 4. **Machine Learning**
- Decision Tree classifier for pattern recognition
- k-Nearest Neighbors (k-NN) for similarity-based diagnosis
- Continuous learning from new cases

### 5. **Knowledge Representation**
- Structured knowledge base with symptom-disease mappings
- Predicate logic representation
- Dynamic knowledge updates

### 6. **Planning & Search**
- Appointment scheduling using planning algorithms
- Hospital/doctor search with optimization
- Resource allocation

### 7. **AI Ethics**
- Patient data privacy protection
- Transparent AI decision-making
- Reliability disclaimers

## Project Structure

```
ai-healthcare-assistant/
├── data/
│   ├── symptoms_diseases.csv       # Training dataset
│   ├── knowledge_base.json         # Disease-symptom mappings
│   └── doctors_hospitals.json      # Healthcare providers
├── src/
│   ├── agent.py                    # Main intelligent agent
│   ├── nlp_chatbot.py             # NLP interface
│   ├── bayesian_reasoner.py       # Bayesian reasoning
│   ├── ml_models.py               # ML classifiers
│   ├── decision_rules.py          # Rule-based system
│   ├── planner.py                 # Appointment scheduling
│   ├── knowledge_base.py          # KB management
│   ├── utils.py                   # Utilities
│   └── ethics.py                  # Ethics guidelines
├── templates/
│   └── index.html                 # Web UI
├── static/
│   ├── css/
│   │   └── style.css             # Styling
│   └── js/
│       └── app.js                # Frontend logic
├── main.py                        # CLI interface
├── app.py                         # Flask web app
├── requirements.txt               # Dependencies
└── README.md                      # Documentation
```

## Installation

1. Clone the repository
2. Install dependencies:
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
python -m nltk.downloader punkt stopwords wordnet
```

## Usage

### Command Line Interface
```bash
python main.py
```

### Web Interface
```bash
python app.py
```
Then open http://localhost:5000 in your browser.

## AI Concepts Implemented

1. **Intelligent Agents**: Goal-based agent architecture
2. **Problem Solving**: Search algorithms for optimal solutions
3. **Knowledge Representation**: Semantic networks and rules
4. **Uncertainty**: Bayesian inference
5. **Machine Learning**: Supervised learning (DT, k-NN)
6. **Planning**: Goal-based planning for scheduling
7. **NLP**: Text processing and understanding
8. **Ethics**: Privacy and transparency

## Technologies Used

- **Python 3.8+**
- **scikit-learn**: Machine learning models
- **NLTK/spaCy**: Natural language processing
- **pgmpy**: Bayesian networks
- **NetworkX**: Graph algorithms and planning
- **Flask**: Web framework
- **Pandas/NumPy**: Data manipulation

## Disclaimer

⚠️ **Important**: This is an educational AI project and should NOT be used as a substitute for professional medical advice, diagnosis, or treatment. Always consult qualified healthcare professionals for medical concerns.

## License

MIT License - Educational purposes only
