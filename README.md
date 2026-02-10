# 🌱 Plant Doctor - AI Plant Health Analysis

A comprehensive plant health analysis web application that uses AI to identify plant species, diagnose diseases, and provide personalized care recommendations including soil analysis, fertilizer suggestions, and daily care tasks.

![Build Difficulty](https://img.shields.io/badge/difficulty-⭐⭐-yellow)
![Python](https://img.shields.io/badge/python-3.11+-blue)
![React](https://img.shields.io/badge/react-18.2-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.15-orange)

## ✨ Features

- **🤖 AI-Powered Plant Identification**: Uses offline TensorFlow model (MobileNetV2) to identify 38+ plant species and diseases
- **🏥 Health Analysis**: Comprehensive disease detection and treatment recommendations
- **🌍 Soil Recommendations**: pH requirements, soil type suggestions, and amendment recommendations
- **🧪 Fertilizer Plans**: NPK ratio recommendations with organic and synthetic options
- **📋 Care Task Generator**: Daily, weekly, monthly, and seasonal care tasks tailored to your plant
- **📊 Analysis History**: Track your plant health over time
- **📱 Responsive Design**: Mobile-first UI that works on all devices
- **💾 Offline ML**: No per-request API costs - runs completely offline

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **TensorFlow 2.15** - Machine learning model inference
- **SQLAlchemy** - Database ORM
- **SQLite/PostgreSQL** - Database
- **Pydantic** - Data validation

### Frontend
- **React 18** - UI framework
- **Vite** - Build tool and dev server
- **Axios** - HTTP client
- **React Dropzone** - File upload
- **Lucide React** - Icon library

### ML Model
- **MobileNetV2** - Lightweight CNN architecture
- **PlantVillage Dataset** - 38 classes of plant diseases
- **TensorFlow Hub** - Pre-trained model source

## 📋 Prerequisites

- **Python 3.11+**
- **Node.js 18+** and npm
- **Git**

## 🚀 Quick Start

### 1. Clone the Repository

```bash
cd C:\Users\TIAA USER\Desktop
cd plant-doctor
```

### 2. Set Up Backend

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
copy .env.example .env

# Initialize database and start server
uvicorn app.main:app --reload
```

The backend API will be available at `http://localhost:8000`

### 3. Set Up Frontend

Open a new terminal:

```bash
# Navigate to frontend directory
cd plant-doctor/frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

### 4. Access the Application

Open your browser and navigate to `http://localhost:5173`

## 📖 Usage Guide

### Analyzing a Plant

1. **Upload Image**: Click or drag-and-drop a clear photo of your plant
2. **Wait for Analysis**: The AI will process the image (~2-3 seconds)
3. **View Results**: Get comprehensive analysis including:
   - Plant species identification
   - Health status and disease detection
   - Soil recommendations
   - Fertilizer plan
   - Care task checklist

### Understanding Results

#### Health Report
- **Healthy**: Plant shows no signs of disease
- **Mild Disease**: Early stage disease, treatment recommended within a week
- **Severe Disease**: Advanced disease, immediate treatment required

#### Soil Advice
- Recommended soil type and pH range
- Soil amendments to improve quality
- Drainage requirements

#### Fertilizer Plan
- NPK ratio recommendations
- Nutrient requirement levels (Nitrogen, Phosphorus, Potassium)
- Application frequency
- Organic and synthetic fertilizer options

#### Care Tasks
- **Daily**: Critical monitoring and watering tasks
- **Weekly**: Regular maintenance activities
- **Monthly**: Periodic care requirements
- **Seasonal**: Season-specific tasks

## 🏗️ Project Structure

```
plant-doctor/
├── backend/                  # FastAPI backend
│   ├── app/
│   │   ├── api/              # API routes
│   │   ├── ml/               # Machine learning models
│   │   ├── services/         # Business logic
│   │   ├── data/             # Plant and fertilizer databases
│   │   ├── config.py         # Configuration
│   │   ├── database.py       # Database setup
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── schemas.py        # Pydantic schemas
│   │   └── main.py           # FastAPI app
│   ├── models/               # ML model files
│   ├── uploads/              # Uploaded images
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                 # React frontend
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── services/         # API client
│   │   ├── hooks/            # Custom React hooks
│   │   ├── styles/           # CSS styles
│   │   ├── App.jsx           # Main app component
│   │   └── main.jsx          # Entry point
│   ├── package.json
│   └── vite.config.js
├── docker-compose.yml
└── README.md
```

## 🔧 API Endpoints

### Analysis
- `POST /api/analyze` - Analyze plant image (now includes automatic treatment plans for diseased plants!)
- `GET /api/history` - Get analysis history
- `GET /api/analysis/{id}` - Get specific analysis
- `DELETE /api/analysis/{id}` - Delete analysis

### Treatment Plans (NEW!)
- `POST /api/treatment-plan` - Create treatment plan for an analysis
- `GET /api/analysis/{analysis_id}/treatment-plan` - Get treatment plan for specific analysis
- `GET /api/treatment-plan/{plan_id}` - Get specific treatment plan
- `PUT /api/treatment-plan/{plan_id}/step/{step_number}` - Update treatment step completion

### Utility
- `GET /health` - Health check
- `GET /api/stats` - Get statistics
- `GET /docs` - API documentation (Swagger UI)

## 🌐 Deployment

### Local Development

Already covered in Quick Start above.

### Docker Deployment

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Cloud Deployment (Recommended)

#### Backend (Railway/Render)

1. Create account on Railway.app or Render.com
2. Connect your GitHub repository
3. Deploy backend:
   - Set environment variables
   - Add PostgreSQL database
   - Deploy from `backend/` directory

#### Frontend (Vercel)

1. Create account on Vercel.com
2. Import your GitHub repository
3. Configure:
   - Build command: `cd frontend && npm run build`
   - Output directory: `frontend/dist`
   - Environment variable: `VITE_API_URL=<your-backend-url>`
4. Deploy

## 🧪 Testing

### Backend Tests

```bash
cd backend
pytest
```

### Frontend Tests

```bash
cd frontend
npm test
```

### Manual Testing

1. **Upload Test**: Upload various plant images
2. **API Test**: Visit `http://localhost:8000/docs` for interactive API testing
3. **History Test**: Verify analysis history displays correctly
4. **Responsive Test**: Test on mobile devices or browser dev tools

## 🤝 Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 Model Training (Advanced)

To train your own model:

1. Download PlantVillage dataset
2. Use the training script (to be added)
3. Replace `models/plant_model.h5` with your trained model
4. Update `PLANT_CLASSES` in `backend/app/ml/model.py`

## 🎯 Roadmap

- [ ] Add more plant species (target: 100+)
- [ ] Implement user accounts and plant libraries
- [ ] Add plant growth tracking over time
- [ ] Integrate weather data for location-specific care
- [ ] Mobile app (React Native/Flutter)
- [ ] Multi-language support
- [ ] Community features (share plants, tips)

## 🐛 Troubleshooting

### Backend won't start
- Check Python version (`python --version` should be 3.11+)
- Ensure all dependencies are installed (`pip install -r requirements.txt`)
- Check if port 8000 is available

### Frontend won't start
- Check Node version (`node --version` should be 18+)
- Delete `node_modules` and run `npm install` again
- Check if port 5173 is available

### Model loading issues
- Ensure TensorFlow is properly installed
- Check model file exists at `backend/models/plant_model.h5`
- Try downloading a pre-trained model from TensorFlow Hub

### CORS errors
- Update `CORS_ORIGINS` in backend `.env` file
- Ensure frontend URL is listed in CORS_ORIGINS

## 📜 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **PlantVillage Dataset** - Training data for plant disease detection
- **TensorFlow Hub** - Pre-trained MobileNetV2 model
- **FastAPI** - Amazing Python web framework
- **React** - Powerful UI library
- **Anthropic Claude** - AI assistant that helped build this project

## 📧 Contact

For questions, issues, or suggestions, please open an issue on GitHub.

---

Built with ❤️ using FastAPI, TensorFlow, and React

**Note**: This application is for educational and informational purposes. For serious plant health issues, consult with professional horticulturists or agricultural extension services.


🧠 Extra Smart Features (Optional but Powerful)

🌦️ Weather-based care reminders

📍 Location-based plant suitability

📆 Watering & fertilizer calendar

🧑‍🌾 Expert / community help

🐕 Pet toxicity warnings

📊 Growth tracking (before/after photos)