# Warehouse Management System (WMS)

A comprehensive warehouse management system built with Django, featuring advanced database operations, real-time analytics, inventory tracking, and automated workflows. **Enterprise-grade solution with complex data relationships and business intelligence!** 🏭📊

## 🚀 Technologies

### Backend
- **Django 4.2** - Python web framework
- **Django REST Framework** - API development
- **PostgreSQL** - Primary database
- **Redis** - Caching and session storage
- **Celery** - Background task processing

### Data Analytics
- **Pandas** - Data manipulation and analysis
- **NumPy** - Numerical computing
- **Matplotlib/Seaborn** - Data visualization
- **Plotly** - Interactive charts and dashboards

### Authentication & Security
- **Django Allauth** - User authentication
- **JWT Tokens** - API authentication
- **OAuth 2.0** - Third-party integrations

### Monitoring & Performance
- **Sentry** - Error tracking
- **Django Debug Toolbar** - Development debugging
- **Cacheops** - Advanced caching

## 🎯 Core Features

### 📦 Inventory Management
- ✅ **Multi-location warehouse support**
- ✅ **Real-time stock tracking**
- ✅ **Barcode/QR code scanning**
- ✅ **Batch and lot tracking**
- ✅ **Expiry date management**
- ✅ **Minimum stock alerts**

### 📊 Analytics & Reporting
- ✅ **Real-time dashboard**
- ✅ **Sales analytics**
- ✅ **Inventory turnover reports**
- ✅ **Profit margin analysis**
- ✅ **Supplier performance metrics**
- ✅ **Custom report generation**

### 🔄 Supply Chain Management
- ✅ **Purchase order management**
- ✅ **Supplier relationship management**
- ✅ **Order fulfillment tracking**
- ✅ **Shipping and receiving**
- ✅ **Quality control workflows**

### 👥 User Management
- ✅ **Role-based access control**
- ✅ **Multi-tenant architecture**
- ✅ **Audit trails**
- ✅ **User activity monitoring**

### 🤖 Automation
- ✅ **Automated reorder points**
- ✅ **Email notifications**
- ✅ **Scheduled reports**
- ✅ **Data import/export**

## 🏗️ Database Architecture

### Core Models
```
Warehouse
├── Location (Zones, Aisles, Shelves)
├── Product
│   ├── Category
│   ├── Supplier
│   └── ProductVariants
├── Inventory
│   ├── StockMovement
│   ├── StockAdjustment
│   └── InventoryCount
├── Orders
│   ├── PurchaseOrder
│   ├── SalesOrder
│   └── TransferOrder
└── Analytics
    ├── SalesMetrics
    ├── InventoryMetrics
    └── PerformanceIndicators
```

## 🛠️ Installation and Setup

1. **Clone the repository:**
```bash
git clone <repository-url>
cd warehouse-management-system
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables:**
```bash
cp .env.example .env
# Edit .env with your database credentials
```

5. **Run migrations:**
```bash
python manage.py makemigrations
python manage.py migrate
```

6. **Create superuser:**
```bash
python manage.py createsuperuser
```

7. **Load sample data:**
```bash
python manage.py load_sample_data
```

8. **Start services:**
```bash
# Start Redis (required for Celery)
redis-server

# Start Celery worker (in new terminal)
celery -A warehouse worker -l info

# Start Celery beat (in new terminal)
celery -A warehouse beat -l info

# Start Django server
python manage.py runserver
```

## 🌐 Access Points

- **Main Dashboard**: http://127.0.0.1:8000/
- **Admin Panel**: http://127.0.0.1:8000/admin/
- **API Documentation**: http://127.0.0.1:8000/api/docs/
- **Analytics Dashboard**: http://127.0.0.1:8000/analytics/

## 📚 API Endpoints

### Authentication
- `POST /api/auth/login/` - User login
- `POST /api/auth/refresh/` - Refresh JWT token
- `POST /api/auth/logout/` - User logout

### Inventory
- `GET /api/inventory/products/` - List products
- `POST /api/inventory/products/` - Create product
- `GET /api/inventory/stock/` - Stock levels
- `POST /api/inventory/movements/` - Record stock movement

### Analytics
- `GET /api/analytics/sales/` - Sales data
- `GET /api/analytics/inventory/` - Inventory metrics
- `GET /api/analytics/reports/` - Generate reports

### Orders
- `GET /api/orders/purchase/` - Purchase orders
- `GET /api/orders/sales/` - Sales orders
- `POST /api/orders/create/` - Create order

## 📊 Analytics Features

### Real-time Dashboards
- **Inventory Overview** - Current stock levels, low stock alerts
- **Sales Analytics** - Revenue trends, top products, customer insights
- **Operational Metrics** - Order fulfillment, shipping times, returns
- **Financial Reports** - Profit margins, cost analysis, ROI

### Advanced Analytics
- **Predictive Analytics** - Demand forecasting, seasonal trends
- **Performance KPIs** - Inventory turnover, order accuracy, fill rates
- **Custom Reports** - Flexible report builder with export options

## 🧪 Testing

```bash
# Run all tests
python manage.py test

# Run with coverage
coverage run --source='.' manage.py test
coverage report

# Run specific test suites
python manage.py test inventory.tests
python manage.py test analytics.tests
```

## 🏗️ Project Structure

```
warehouse/
├── manage.py
├── warehouse/              # Main project settings
├── inventory/             # Inventory management app
├── analytics/             # Analytics and reporting app
├── orders/                # Order management app
├── suppliers/             # Supplier management app
├── users/                 # User management app
├── api/                   # REST API app
├── dashboard/             # Dashboard views
├── templates/             # HTML templates
├── static/                # Static files
├── media/                 # Uploaded files
├── tests/                 # Test suites
├── management/            # Custom commands
└── requirements.txt
```

## 🔧 Configuration

### Environment Variables
- `SECRET_KEY` - Django secret key
- `DEBUG` - Debug mode
- `DATABASE_URL` - PostgreSQL connection
- `REDIS_URL` - Redis connection
- `CELERY_BROKER_URL` - Celery broker
- `SENTRY_DSN` - Sentry error tracking

### Database Optimization
- **Connection pooling** with django-db-connection-pool
- **Query optimization** with select_related and prefetch_related
- **Database indexing** for performance
- **Caching strategies** with Redis

## 🚀 Deployment

### Production Ready
- **Docker support** with docker-compose
- **Gunicorn** for WSGI server
- **Nginx** for reverse proxy
- **PostgreSQL** for production database
- **Redis** for caching and sessions

### Cloud Deployment
- **AWS** - EC2, RDS, ElastiCache
- **Google Cloud** - Compute Engine, Cloud SQL
- **Azure** - App Service, Azure Database
- **Heroku** - Platform as a Service

## 📈 Performance Features

- **Database optimization** with proper indexing
- **Caching layers** for frequently accessed data
- **Background processing** for heavy operations
- **API rate limiting** and throttling
- **Database connection pooling**

## 🎯 Portfolio Highlights

This Warehouse Management System demonstrates:

- **Complex Database Design** - Multi-table relationships, constraints, triggers
- **Advanced Analytics** - Data processing, visualization, reporting
- **Real-time Operations** - Live updates, notifications, monitoring
- **Scalable Architecture** - Microservices-ready, cloud deployment
- **Enterprise Features** - Multi-tenant, role-based access, audit trails
- **API Development** - RESTful APIs, documentation, authentication
- **Background Processing** - Celery tasks, scheduled jobs, queues
- **Data Visualization** - Interactive charts, dashboards, reports
- **Performance Optimization** - Caching, indexing, query optimization
- **Testing & Quality** - Comprehensive test coverage, CI/CD ready

Perfect for showcasing advanced backend development, database design, and business intelligence skills! 🎯

## 📄 License

This project is licensed under the MIT License.
