# Insure360-GH: Ghana Insurance Platform

A comprehensive, IFRS 17-compliant insurance management platform designed specifically for the Ghanaian insurance market.

## 🎯 Overview

Insure360-GH is an enterprise-grade insurance platform that provides end-to-end insurance operations management while ensuring compliance with IFRS 17 standards and Ghana's National Insurance Commission (NIC) regulatory requirements.

## 🚀 Key Features

### Core Insurance Operations
- **Product Management**: Flexible product factory with versioning
- **Underwriting**: Automated risk assessment and decision tracking
- **Policy Administration**: Full lifecycle management from quote to renewal
- **Claims Management**: FNOL to settlement with fraud detection
- **Billing & Collections**: Multi-channel including Mobile Money integration
- **Reinsurance**: Treaty management, ceding, and recoveries

### IFRS 17 Compliance
- **Measurement Models**: GMM/BBA, PAA, VFA implementations
- **CSM Management**: Automated rollforward and release patterns
- **Risk Adjustment**: Multiple calculation methods
- **Transition Support**: Full, Modified, and Fair Value approaches
- **Financial Reporting**: Automated journal entries and disclosures

### Regulatory Compliance
- **NIC Solvency Frameworks**: Both Life and Non-Life calculations
- **SDR Reporting**: Automated Statutory Data Return generation
- **Early Warning System**: Threshold monitoring and alerts
- **Stress Testing**: Regulatory scenario analysis

### Enterprise Features
- **CRM**: Lead management and opportunity tracking
- **HR Management**: Employee, role, and competency tracking
- **Analytics**: Real-time dashboards and BI capabilities
- **Risk Management**: ORSA-style dashboards and KRI tracking

## 🏗️ Architecture

### Technology Stack

#### Backend
- **Framework**: FastAPI (Python 3.11)
- **Database**: PostgreSQL 15
- **Cache**: Redis 7
- **Message Queue**: Apache Kafka
- **Task Queue**: Celery
- **API**: RESTful with OpenAPI documentation

#### Frontend
- **Framework**: Next.js 14 with React 18
- **UI Library**: Material-UI v5
- **State Management**: Redux Toolkit
- **Data Fetching**: React Query
- **Charts**: Chart.js, Recharts

#### Infrastructure
- **Containerization**: Docker & Docker Compose
- **Monitoring**: Prometheus & Grafana
- **Reverse Proxy**: Nginx
- **CI/CD**: GitHub Actions

## 📁 Project Structure

```
INSURE360-GH/
├── backend/
│   ├── app/
│   │   ├── api/           # API endpoints
│   │   ├── core/          # Core configurations
│   │   ├── db/            # Database setup
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   └── utils/         # Utilities
│   ├── tests/             # Test suite
│   └── requirements.txt   # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── app/           # Next.js app directory
│   │   ├── components/    # React components
│   │   ├── services/      # API services
│   │   ├── store/         # Redux store
│   │   └── utils/         # Utilities
│   └── package.json       # Node dependencies
├── infrastructure/
│   ├── nginx/             # Nginx configuration
│   ├── prometheus/        # Monitoring config
│   └── grafana/           # Dashboard configs
├── docs/                  # Documentation
├── tests/                 # Integration tests
└── docker-compose.yml     # Container orchestration
```

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/your-org/insure360-gh.git
cd insure360-gh
```

2. **Set up environment variables**
```bash
cp backend/.env.example backend/.env
# Edit .env with your configuration
```

3. **Start with Docker Compose**
```bash
docker-compose up -d
```

4. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/api/v1/docs
- Grafana: http://localhost:3001 (admin/admin)

### Local Development

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

## 📊 Database Setup

Run migrations:
```bash
cd backend
alembic upgrade head
```

Seed initial data:
```bash
python scripts/seed_data.py
```

## 🔒 Security

- JWT-based authentication
- Role-based access control (RBAC)
- API rate limiting
- Input validation and sanitization
- SQL injection prevention
- XSS protection
- CORS configuration

## 📈 Performance

- Async/await for non-blocking I/O
- Database connection pooling
- Redis caching for frequently accessed data
- Lazy loading and pagination
- Query optimization with indexes
- CDN for static assets

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest tests/ --cov=app --cov-report=html
```

### Frontend Tests
```bash
cd frontend
npm test
```

### E2E Tests
```bash
npm run test:e2e
```

## 📚 API Documentation

Interactive API documentation is available at:
- Swagger UI: http://localhost:8000/api/v1/docs
- ReDoc: http://localhost:8000/api/v1/redoc

## 🌍 Deployment

### Production Deployment

1. **Build production images**
```bash
docker-compose -f docker-compose.prod.yml build
```

2. **Deploy to Kubernetes**
```bash
kubectl apply -f k8s/
```

### Environment Variables

Key environment variables:
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `SECRET_KEY`: Application secret key
- `ENVIRONMENT`: development/staging/production
- `NIC_API_KEY`: NIC integration API key

## 📊 Monitoring

### Metrics
- Prometheus metrics endpoint: `/metrics`
- Custom business metrics tracked
- System resource monitoring

### Dashboards
Pre-configured Grafana dashboards for:
- System metrics
- Business KPIs
- IFRS 17 metrics
- Solvency monitoring

## 🤝 Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on our code of conduct and the process for submitting pull requests.

## 📄 License

This project is proprietary software. See [LICENSE](LICENSE) for details.

## 🆘 Support

For support, email support@insure360gh.com or create an issue in the repository.

## 🙏 Acknowledgments

- IFRS Foundation for IFRS 17 standards
- National Insurance Commission of Ghana
- Open source community for the amazing tools

## 📝 Changelog

See [CHANGELOG.md](CHANGELOG.md) for a list of changes.

## 🔮 Roadmap

- [ ] Mobile application (React Native)
- [ ] AI-powered underwriting
- [ ] Blockchain for claims processing
- [ ] Advanced fraud detection ML models
- [ ] Multi-tenant SaaS version
- [ ] Integration with more payment providers

---

Built with ❤️ for the Ghanaian insurance industry