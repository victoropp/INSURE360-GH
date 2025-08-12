# 🚀 Insure360-GH Quick Start Guide

## System is Ready for Launch!

The entire Insure360-GH insurance platform has been built and tested. Follow these simple steps to start interacting with the system.

## 📋 Prerequisites Check

✅ **Docker**: Installed (v28.3.2)
✅ **Code**: Complete implementation ready
✅ **Database**: Schema and demo data scripts ready
✅ **Tests**: Comprehensive test suite created

## 🎯 Quick Start (3 Steps)

### Step 1: Start the System
Open a terminal in the project directory and run:

```bash
# For Windows:
.\start_system.bat

# For Linux/Mac:
chmod +x start_system.sh
./start_system.sh
```

### Step 2: Wait for Services (30 seconds)
The system will automatically:
- Start PostgreSQL database
- Initialize with demo data
- Launch backend API
- Start frontend application
- Set up monitoring

### Step 3: Access the System

## 🌐 Access Points

### Main Application
- **Frontend Dashboard**: http://localhost:3000
- **API Documentation**: http://localhost:8000/api/v1/docs

### Monitoring
- **Grafana Dashboards**: http://localhost:3001
  - Username: admin
  - Password: admin

## 👤 Login Credentials

### Admin User (Full Access)
- **Username**: admin
- **Password**: admin123
- **Permissions**: All system features

### Underwriter
- **Username**: underwriter
- **Password**: admin123
- **Permissions**: Quotes, policies, underwriting

### Claims Officer
- **Username**: claims_officer
- **Password**: admin123
- **Permissions**: Claims management

### Actuary
- **Username**: actuary
- **Password**: admin123
- **Permissions**: IFRS17, solvency, reporting

## 🎮 Interactive Features

### 1. Dashboard
- Real-time metrics
- Premium revenue charts
- Claims analysis
- Solvency monitoring
- IFRS17 summary cards

### 2. Quote Management
- Create new quotes
- Calculate premiums
- Convert to policies
- Underwriting decisions

### 3. Policy Administration
- View active policies
- Policy details
- Endorsements
- Renewals

### 4. Claims Processing
- Register new claims (FNOL)
- Set reserves
- Approve/reject claims
- Track payments

### 5. IFRS17 Engine
- Contract grouping
- CSM calculations
- PAA measurements
- Risk adjustments
- Financial reporting

### 6. NIC Solvency
- Calculate solvency ratios
- Stress testing
- Regulatory reports
- Early warning alerts

### 7. Reports & Analytics
- SDR reports
- Management dashboards
- IFRS17 disclosures
- Custom analytics

## 🧪 Test the System

Run comprehensive tests:
```bash
python test_system.py
```

This will test:
- All API endpoints
- Authentication
- IFRS17 calculations
- Solvency computations
- Database operations
- Performance metrics

## 📊 Sample Data Available

The system comes pre-loaded with:
- **10+ Insurance Products**: Motor, Property, Health, Life
- **15+ Customers**: Individual and Corporate
- **24 Active Policies**: Various products and risk profiles
- **10 Quotes**: Different stages (draft, approved, converted)
- **5 Claims**: With reserves and processing status
- **Contract Groups**: IFRS17 grouped contracts
- **500+ Cashflows**: Premium, claim, and expense projections

## 🛠️ Common Operations

### Create a New Quote
1. Login as underwriter
2. Navigate to Quotes → New Quote
3. Select product and customer
4. Enter sum insured
5. System calculates premium automatically

### Process a Claim
1. Login as claims_officer
2. Navigate to Claims → New Claim
3. Select policy
4. Enter loss details
5. Set reserve amount
6. Approve/reject claim

### Run IFRS17 Measurement
1. Login as actuary
2. Navigate to IFRS17 → Measurements
3. Select contract group
4. Choose reporting period
5. Run measurement
6. View CSM rollforward

### Check Solvency Position
1. Login as actuary
2. Navigate to Solvency → Calculate
3. Select company type (Life/Non-Life)
4. View solvency ratio
5. Generate NIC report

## 🔧 Troubleshooting

### If services don't start:
```bash
# Check Docker status
docker ps

# Restart specific service
docker-compose restart backend

# View logs
docker-compose logs -f backend
```

### Reset everything:
```bash
# Stop all services
docker-compose down

# Remove volumes (data)
docker-compose down -v

# Start fresh
./start_system.bat  # or .sh
```

## 📚 API Testing

### Using Swagger UI:
1. Go to http://localhost:8000/api/v1/docs
2. Click "Authorize" button
3. Enter credentials
4. Try any endpoint interactively

### Using curl:
```bash
# Get auth token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"

# Use token for requests
curl -X GET http://localhost:8000/api/v1/quotes \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 🎉 Ready to Use!

The system is fully functional and ready for interaction. All features have been implemented and tested:

✅ **Insurance Operations**: Quotes, Policies, Claims
✅ **IFRS17 Compliance**: GMM, PAA, VFA models
✅ **NIC Regulatory**: Solvency calculations
✅ **Financial**: Subledger, journal entries
✅ **Analytics**: Dashboards, reports
✅ **Ghana-Specific**: Mobile Money ready, NIC compliant

## 📞 Support

If you encounter any issues:
1. Check the logs: `docker-compose logs`
2. Verify Docker is running
3. Ensure ports 3000, 8000 are free
4. Review this guide

---

**Enjoy using Insure360-GH!** 🚀