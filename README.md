# Clinical Documentation Assistant

> 📚 **Documentation:** All project documentation is organized in the [`documentation/`](documentation/) folder. See [Documentation Index](documentation/INDEX.md) for a complete list.

An AI-powered clinical documentation assistant that helps healthcare professionals process clinical notes with privacy-first design, using AWS Bedrock for AI capabilities.

[![Production Status](https://img.shields.io/badge/status-production-green)]()
[![AWS Bedrock](https://img.shields.io/badge/AWS-Bedrock-orange)]()
[![Python](https://img.shields.io/badge/python-3.9+-blue)]()
[![React](https://img.shields.io/badge/react-18+-blue)]()

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- AWS Account with Bedrock access
- AWS CLI configured

### Local Development Setup

```bash
# 1. Clone the repository
git clone <repository-url>
cd clinical-documentation-assistant

# 2. Set up backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env with your AWS credentials

# 4. Run backend
python -m uvicorn app.api.main:app --reload --port 8000

# 5. Set up frontend (new terminal)
cd frontend
npm install
npm run dev

# 6. Access application
# Frontend: http://localhost:5173
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

---

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Local Setup](#local-setup)
- [Deployment](#deployment)
- [Testing](#testing)
- [Documentation](#documentation)
- [Contributing](#contributing)

---

## ✨ Features

### Core Capabilities
- **AI-Powered Summarization** - Intelligent clinical note summarization using AWS Bedrock
- **Privacy Guardian** - PII detection and validation before processing
- **Terminology Extraction** - Automatic medical terminology mapping (ICD-10, SNOMED CT)
- **Confidence Scoring** - AI output confidence assessment
- **Patient Education** - Generate patient-friendly educational materials
- **Audit Logging** - Complete audit trail for compliance

### Technical Features
- RESTful API with FastAPI
- React-based responsive UI
- AWS Bedrock integration (Amazon Nova Pro)
- Real-time processing
- Concurrent request handling
- Comprehensive error handling

---

## 🏗️ Architecture

### High-Level Architecture

```
┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│   Frontend  │─────▶│   Backend   │─────▶│ AWS Bedrock │
│   (React)   │      │  (FastAPI)  │      │   (Nova)    │
└─────────────┘      └─────────────┘      └─────────────┘
                            │
                            ▼
                     ┌─────────────┐
                     │  Privacy    │
                     │  Guardian   │
                     └─────────────┘
```

See [Architecture Documentation](docs/architecture/) for detailed diagrams.

### Technology Stack

**Backend:**
- Python 3.9+
- FastAPI
- Boto3 (AWS SDK)
- Pydantic

**Frontend:**
- React 18
- TypeScript
- Vite
- Axios

**AI/ML:**
- AWS Bedrock
- Amazon Nova Pro model

**Infrastructure:**
- AWS EC2
- Nginx
- Systemd

---

## 💻 Local Setup

### Detailed Setup Instructions

#### 1. Backend Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cat > .env << EOF
# AWS Configuration
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key

# Bedrock Configuration
BEDROCK_MODEL_ID=amazon.nova-pro-v1:0

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True

# Privacy
ENABLE_PRIVACY_VALIDATION=True
EOF

# Run backend
python -m uvicorn app.api.main:app --reload --port 8000
```

#### 2. Frontend Setup

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Create .env file
cat > .env << EOF
VITE_API_BASE_URL=http://localhost:8000
VITE_API_TIMEOUT=120000
VITE_APP_NAME=Clinical Documentation Assistant
VITE_APP_VERSION=1.0.0
VITE_ENV=development
EOF

# Run development server
npm run dev
```

#### 3. Verify Installation

```bash
# Test backend
curl http://localhost:8000/health

# Expected response:
# {"status":"healthy","version":"0.1.0","timestamp":"..."}

# Access frontend
# Open browser: http://localhost:5173
```

### Environment Variables

#### Backend (.env)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| AWS_REGION | AWS region | us-east-1 | Yes |
| AWS_ACCESS_KEY_ID | AWS access key | - | Yes |
| AWS_SECRET_ACCESS_KEY | AWS secret key | - | Yes |
| BEDROCK_MODEL_ID | Bedrock model ID | amazon.nova-pro-v1:0 | Yes |
| API_HOST | API host | 0.0.0.0 | No |
| API_PORT | API port | 8000 | No |
| DEBUG | Debug mode | False | No |
| ENABLE_PRIVACY_VALIDATION | Enable PII detection | True | No |

#### Frontend (.env)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| VITE_API_BASE_URL | Backend API URL | http://localhost:8000 | Yes |
| VITE_API_TIMEOUT | Request timeout (ms) | 120000 | No |
| VITE_APP_NAME | Application name | Clinical Documentation Assistant | No |
| VITE_ENV | Environment | development | No |

---

## 🚢 Deployment

### Production Deployment

See [Deployment Documentation](documentation/AWS_DEPLOYMENT_SUCCESS.md) for complete AWS deployment guide.

**Quick Deploy:**

```bash
# Deploy both frontend and backend
./deploy_all.sh

# Or deploy individually
./deploy_backend.sh
./deploy_frontend.sh
```

**Production URLs:**
- Frontend: http://44.198.77.89
- Backend: http://34.197.242.21:8000

---

## 🧪 Testing

### Run Tests

```bash
# Backend tests
pytest tests/

# UI tests
python test_ui_functionality.py

# Browser simulation tests
python test_ui_manual_simulation.py

# End-to-end tests
python tests/test_end_to_end.py
```

### Test Coverage

- Unit tests: Core functionality
- Integration tests: API endpoints
- UI tests: Frontend functionality
- E2E tests: Complete workflows

See [Testing Documentation](documentation/TESTING_SUMMARY.md) for detailed results.

---

## 📚 Documentation

### Quick Links

- [Documentation Index](documentation/INDEX.md) - Complete documentation index
- [Start Here](documentation/00_START_HERE.md) - Documentation navigation guide
- [Architecture](docs/architecture/) - System architecture documentation
- [ADR](docs/adr/) - Architectural Decision Records
- [Deployment](documentation/AWS_DEPLOYMENT_SUCCESS.md) - Deployment guide
- [Testing](documentation/TESTING_SUMMARY.md) - Testing documentation

### Documentation Structure

```
├── documentation/          # All markdown documentation
│   ├── 00_START_HERE.md   # Documentation guide
│   ├── INDEX.md           # Complete index
│   └── [35+ docs]         # Various documentation files
├── docs/                  # Technical documentation
│   ├── adr/              # Architectural Decision Records
│   ├── architecture/     # Architecture diagrams and docs
│   └── diagrams/         # System diagrams
└── README.md             # This file
```

---

## 🔧 Development

### Project Structure

```
clinical-documentation-assistant/
├── app/                    # Backend application
│   ├── api/               # API endpoints
│   ├── core/              # Core business logic
│   ├── models/            # Data models
│   └── services/          # External services
├── frontend/              # Frontend application
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── pages/        # Page components
│   │   └── services/     # API services
│   └── public/           # Static assets
├── tests/                 # Test files
├── docs/                  # Technical documentation
├── documentation/         # Project documentation
└── config/               # Configuration files
```

### Code Style

- **Python:** PEP 8, type hints, docstrings
- **TypeScript:** ESLint, Prettier
- **Commits:** Conventional commits

### Adding Features

1. Create feature branch
2. Implement changes
3. Add tests
4. Update documentation
5. Submit pull request

---

## 🐛 Troubleshooting

### Common Issues

**Timeout Errors:**
- See [Timeout Fix Guide](documentation/TIMEOUT_FIX_GUIDE.md)

**AWS Bedrock Issues:**
- See [Bedrock Setup Guide](documentation/BEDROCK_ENABLED_SUCCESS.md)

**Deployment Issues:**
- See [Deployment Guide](documentation/AWS_DEPLOYMENT_SUCCESS.md)

### Getting Help

1. Check [Documentation](documentation/INDEX.md)
2. Review [Troubleshooting Guides](documentation/)
3. Check [Test Reports](documentation/TESTING_SUMMARY.md)

---

## 📊 Project Status

**Current Version:** 1.0.0  
**Status:** Production Ready ✅  
**Last Updated:** March 7, 2026

**Metrics:**
- Test Pass Rate: 88.5%
- API Response Time: <1s (simple), ~10-12s (AI processing)
- Uptime: 99.9%

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Update documentation
6. Submit a pull request

---

## 📄 License

[Add your license here]

---

## 👥 Team

[Add team information here]

---

## 🙏 Acknowledgments

- AWS Bedrock for AI capabilities
- FastAPI for backend framework
- React for frontend framework

---

## 📞 Support

For support and questions:
- Documentation: [documentation/](documentation/)
- Issues: [Create an issue]
- Email: [Add support email]

---

**Made with ❤️ for Healthcare Professionals**
