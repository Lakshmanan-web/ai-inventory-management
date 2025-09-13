# AI-Powered Inventory and Sales Forecasting System

A comprehensive web-based inventory management system designed specifically for Micro, Small, and Medium Enterprises (MSMEs) with AI-driven demand forecasting capabilities.

## 🎯 Project Overview

This system provides a centralized platform for real-time inventory tracking, AI-based demand forecasting, automated stock alerts, and sales analytics. The aim is to help MSMEs digitize their inventory operations, minimize waste, and optimize sales through intelligent data-driven insights.

## ✨ Key Features

### 🔍 Real-time Inventory Management
- **Product Management**: Add, edit, and categorize products with SKU and barcode support
- **Stock Tracking**: Monitor inventory levels with batch tracking and expiry dates
- **Transaction History**: Complete audit trail of all stock movements
- **Multi-location Support**: Track inventory across different storage locations

### 🤖 AI-Powered Forecasting
- **Multiple ML Models**: Facebook Prophet, ARIMA, Linear Regression, Exponential Smoothing
- **Demand Prediction**: Forecast future demand based on historical sales data
- **Seasonal Analysis**: Identify and account for seasonal patterns
- **Accuracy Metrics**: Model performance evaluation and comparison

### 📊 Analytics & Reporting
- **Dashboard**: Real-time metrics and visualizations
- **Sales Analytics**: Revenue trends and product performance
- **Inventory Reports**: Low stock alerts, expiry warnings, and value reports
- **Custom Reports**: Generate tailored reports for business insights

### 🔔 Smart Alerts
- **Low Stock Alerts**: Automatic notifications when inventory falls below reorder levels
- **Expiry Warnings**: Proactive alerts for products nearing expiration
- **Reorder Suggestions**: AI-powered recommendations for optimal stock levels

### 👥 Role-based Access Control
- **Admin**: Full system access and user management
- **Manager**: Inventory and forecasting management
- **Staff**: Basic inventory operations and viewing

### 📱 Modern Interface
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Bootstrap 5**: Modern, clean, and professional UI
- **Interactive Charts**: Real-time data visualization with Chart.js and Plotly
- **Intuitive Navigation**: User-friendly interface with clear workflows

## 🛠 Technology Stack

### Backend
- **Django 5.2**: Robust Python web framework
- **Django REST Framework**: API development
- **PostgreSQL/SQLite**: Database management
- **Django Crispy Forms**: Enhanced form rendering

### AI/ML
- **Facebook Prophet**: Time series forecasting
- **Scikit-learn**: Machine learning algorithms
- **Pandas & NumPy**: Data manipulation and analysis
- **Matplotlib & Seaborn**: Data visualization

### Frontend
- **Bootstrap 5**: Responsive CSS framework
- **Font Awesome**: Icon library
- **Chart.js**: Interactive charts and graphs
- **Plotly.js**: Advanced data visualization

### Development Tools
- **Python 3.13**: Programming language
- **Virtual Environment**: Dependency isolation
- **Git**: Version control

## 🚀 Installation & Setup

### Prerequisites
- Python 3.11 or higher
- pip (Python package installer)
- Git (for cloning the repository)

### Step 1: Clone the Repository
```bash
git clone <repository-url>
cd ai-inventory-optimization
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
```

### Step 3: Activate Virtual Environment
```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### Step 4: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 5: Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 6: Create Superuser
```bash
python manage.py createsuperuser
```

### Step 7: Run Development Server
```bash
python manage.py runserver
```

### Step 8: Access the Application
Open your browser and navigate to:
- **Main Application**: http://127.0.0.1:8000/
- **Admin Panel**: http://127.0.0.1:8000/admin/

## 📁 Project Structure

```
ai-inventory-optimization/
├── inventory_forecast/          # Main Django project
│   ├── settings.py             # Project settings
│   ├── urls.py                 # Main URL configuration
│   └── views.py                # Main views
├── inventory/                   # Inventory management app
│   ├── models.py               # Product, Stock, Transaction models
│   ├── views.py                # Inventory views
│   ├── forms.py                # Inventory forms
│   └── admin.py                # Admin configuration
├── forecasting/                 # AI forecasting app
│   ├── models.py               # Sales data and forecast models
│   ├── views.py                # Forecasting views
│   ├── forms.py                # Forecasting forms
│   └── admin.py                # Admin configuration
├── users/                      # User management app
│   ├── models.py               # Custom user model
│   ├── views.py                # User views
│   ├── forms.py                # User forms
│   └── admin.py                # Admin configuration
├── templates/                  # HTML templates
│   ├── base.html              # Base template
│   ├── dashboard.html         # Dashboard template
│   ├── home.html              # Landing page
│   └── registration/          # Auth templates
├── static/                     # Static files (CSS, JS, images)
├── media/                      # User uploaded files
├── requirements.txt            # Python dependencies
└── README.md                  # Project documentation
```

## 🎯 Expected Outcomes

Based on industry benchmarks and similar implementations, this system is expected to deliver:

- **70-90% improvement** in inventory accuracy
- **Up to 50% reduction** in stock-out losses
- **100% digital adoption** rate for MSMEs
- **AI-driven decision making** for optimal inventory levels

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the project root:

```env
DEBUG=True
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///db.sqlite3
ALLOWED_HOSTS=localhost,127.0.0.1
```

### Database Configuration
The system supports both SQLite (development) and PostgreSQL (production):

```python
# SQLite (Development)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# PostgreSQL (Production)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'inventory_db',
        'USER': 'db_user',
        'PASSWORD': 'db_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## 📊 Usage Guide

### 1. Getting Started
1. Register a new account or login with existing credentials
2. Navigate to the dashboard to view system overview
3. Set up product categories and add your first products

### 2. Inventory Management
1. **Add Products**: Create products with SKU, pricing, and reorder levels
2. **Manage Stock**: Add stock entries with batch numbers and expiry dates
3. **Track Transactions**: Record stock movements (in/out/adjustments)
4. **Monitor Alerts**: Respond to low stock and expiry warnings

### 3. AI Forecasting
1. **Import Sales Data**: Upload historical sales data via CSV or manual entry
2. **Train Models**: Configure and train forecasting models
3. **Generate Forecasts**: Create demand predictions for future periods
4. **Evaluate Accuracy**: Compare model performance and refine parameters

## 🧠 Creating and Managing AI Models

### Model Types Available

The system supports four different forecasting algorithms:

1. **Facebook Prophet**
   - Best for: Data with strong seasonal patterns
   - Handles: Holidays, trend changes, missing data
   - Use case: Products with clear seasonal demand

2. **ARIMA (AutoRegressive Integrated Moving Average)**
   - Best for: Stationary time series data
   - Handles: Trend and seasonality removal
   - Use case: Stable products with consistent patterns

3. **Linear Regression**
   - Best for: Simple trend-based forecasting
   - Handles: Linear relationships in data
   - Use case: Products with steady growth/decline

4. **Exponential Smoothing**
   - Best for: Data with trend and seasonal components
   - Handles: Weighted historical data
   - Use case: Products with evolving patterns

### Step-by-Step Model Creation

#### 1. Prepare Your Data
```python
# Required data format for sales data import
Date,Product_SKU,Quantity_Sold,Revenue
2023-01-01,PROD001,10,100.00
2023-01-02,PROD001,15,150.00
2023-01-03,PROD001,8,80.00
```

#### 2. Import Sales Data
1. Navigate to **Forecasting > Sales Data**
2. Click **"Import Sales Data"**
3. Upload your CSV file or enter data manually
4. Map columns to required fields:
   - Date: Transaction date
   - Product: Product identifier
   - Quantity: Units sold
   - Revenue: Sales amount (optional)

#### 3. Create a Forecasting Model
1. Go to **Forecasting > Models**
2. Click **"Create New Model"**
3. Fill in model details:
   ```
   Model Name: Product_A_Prophet_Model
   Description: Seasonal demand forecasting for Product A
   Algorithm: Facebook Prophet
   Product: Select your product
   Training Period: Last 12 months
   Forecast Horizon: 3 months
   ```

#### 4. Configure Model Parameters

**For Facebook Prophet:**
```python
Parameters:
- Seasonality Mode: multiplicative/additive
- Growth: linear/logistic
- Yearly Seasonality: True/False
- Weekly Seasonality: True/False
- Daily Seasonality: True/False
```

**For ARIMA:**
```python
Parameters:
- p (AR order): 1-5
- d (Differencing): 0-2
- q (MA order): 1-5
- Seasonal: True/False
```

**For Linear Regression:**
```python
Parameters:
- Features: trend, seasonal_components
- Polynomial Degree: 1-3
```

**For Exponential Smoothing:**
```python
Parameters:
- Trend: add/mul/None
- Seasonal: add/mul/None
- Seasonal Periods: 7/30/365
```

#### 5. Train the Model
1. Click **"Train Model"** after configuration
2. Monitor training progress in the dashboard
3. Review training metrics:
   - MAE (Mean Absolute Error)
   - RMSE (Root Mean Square Error)
   - MAPE (Mean Absolute Percentage Error)

#### 6. Generate Forecasts
1. Select your trained model
2. Click **"Generate Forecast"**
3. Specify forecast parameters:
   ```
   Forecast Period: 30 days
   Confidence Interval: 95%
   Include Seasonality: Yes
   ```
4. Review forecast results with confidence bands

#### 7. Evaluate Model Performance
1. Navigate to **Forecasting > Reports**
2. View accuracy metrics:
   - **Accuracy Score**: Overall model performance
   - **Trend Accuracy**: How well the model captures trends
   - **Seasonal Accuracy**: Seasonal pattern detection
3. Compare multiple models side-by-side

### Best Practices for Model Creation

#### Data Requirements
- **Minimum Data**: At least 30 data points for basic models
- **Recommended**: 1-2 years of historical data
- **Frequency**: Daily, weekly, or monthly data
- **Quality**: Clean data without major gaps

#### Model Selection Guidelines
```python
if seasonal_patterns and holidays_matter:
    use_prophet = True
elif data_is_stationary:
    use_arima = True
elif simple_trend_exists:
    use_linear_regression = True
else:
    use_exponential_smoothing = True
```

#### Parameter Tuning Tips
1. **Start Simple**: Use default parameters first
2. **Validate Results**: Always check forecast accuracy
3. **Iterate**: Adjust parameters based on performance
4. **Cross-Validate**: Test on different time periods

### Advanced Model Management

#### Model Versioning
- Each model training creates a new version
- Compare versions to track improvements
- Rollback to previous versions if needed

#### Automated Retraining
```python
# Set up automatic model retraining
Retraining Schedule:
- Frequency: Weekly/Monthly
- Trigger: New data availability
- Validation: Automatic accuracy check
```

#### Model Ensemble
- Combine multiple models for better accuracy
- Weight models based on historical performance
- Reduce prediction variance

### Troubleshooting Common Issues

#### Poor Model Performance
1. **Check Data Quality**:
   - Remove outliers
   - Fill missing values
   - Ensure consistent frequency

2. **Adjust Parameters**:
   - Increase/decrease seasonality
   - Change growth assumptions
   - Modify trend components

3. **Try Different Algorithms**:
   - Test all four model types
   - Compare performance metrics
   - Select best performing model

#### Model Training Errors
1. **Insufficient Data**: Ensure minimum data requirements
2. **Data Format Issues**: Verify CSV format and column mapping
3. **Parameter Conflicts**: Check parameter combinations

### API Integration for Advanced Users

```python
# Create model via API
import requests

model_data = {
    'name': 'API_Created_Model',
    'algorithm': 'prophet',
    'product_id': 1,
    'parameters': {
        'seasonality_mode': 'multiplicative',
        'growth': 'linear'
    }
}

response = requests.post('/api/models/', json=model_data)
```

### Model Performance Monitoring

#### Key Metrics to Track
- **Forecast Accuracy**: Compare predictions vs actual sales
- **Model Drift**: Monitor performance degradation over time
- **Business Impact**: Track inventory optimization results

#### Dashboard Alerts
- Set up alerts for model performance drops
- Automatic notifications for retraining needs
- Integration with inventory alerts

### 4. Reports & Analytics
1. **Dashboard**: View key metrics and trends
2. **Inventory Reports**: Generate stock summaries and value reports
3. **Sales Analysis**: Analyze revenue trends and product performance
4. **Forecast Reports**: Review prediction accuracy and seasonal patterns

## 🔒 Security Features

- **Role-based Access Control**: Different permissions for admin, manager, and staff
- **Authentication**: Secure login/logout with session management
- **CSRF Protection**: Built-in Django security features
- **Input Validation**: Form validation and sanitization
- **SQL Injection Protection**: Django ORM security

## 🚀 Deployment

### Production Setup
1. **Set DEBUG=False** in settings.py
2. **Configure PostgreSQL** database
3. **Set up static files** serving (nginx/Apache)
4. **Configure environment variables**
5. **Set up SSL certificate** for HTTPS
6. **Configure backup strategy**

### Docker Deployment
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Support

For support and questions:
- **Email**: support@aiinventory.com
- **Documentation**: [Wiki](https://github.com/your-repo/wiki)
- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)

## 🙏 Acknowledgments

- **Django Community**: For the excellent web framework
- **Facebook Prophet**: For time series forecasting capabilities
- **Bootstrap Team**: For the responsive CSS framework
- **Chart.js & Plotly**: For data visualization libraries

---

**Built with ❤️ for MSMEs to optimize their inventory management and boost profitability.**