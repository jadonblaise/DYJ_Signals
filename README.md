# DYJ Signals - Crypto Trading Signals Platform

A full-stack web application for managing crypto trading signals subscriptions with payment processing via blockchain (TRON/USDT), Telegram integration, and a modern React frontend.

## 🚀 Features

- **User Authentication & Authorization** - JWT-based authentication system
- **Subscription Management** - Multiple subscription tiers (Basic, Premium, Elite)
- **Blockchain Payments** - USDT payments via TRON (TRC-20) network
- **Telegram Integration** - Automated group invites based on subscription tier
- **Blog System** - SEO-optimized blog with categories and comments
- **Testimonials** - User testimonials and success stories
- **Admin Dashboard** - Django admin interface for content management
- **Responsive Design** - Modern UI built with React and Tailwind CSS

## 🛠️ Tech Stack

### Backend
- **Django 5.0.1** - Python web framework
- **Django REST Framework** - RESTful API
- **PostgreSQL** - Database
- **Redis** - Caching and Celery broker
- **Celery** - Asynchronous task processing
- **Web3.py** - Blockchain interaction
- **python-telegram-bot** - Telegram bot integration

### Frontend
- **React 19** - UI library
- **Vite** - Build tool and dev server
- **React Router** - Client-side routing
- **Tailwind CSS** - Utility-first CSS framework
- **Axios** - HTTP client
- **Lucide React** - Icon library

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.12+** - [Download Python](https://www.python.org/downloads/)
- **Node.js 18+** - [Download Node.js](https://nodejs.org/)
- **PostgreSQL 14+** - [Download PostgreSQL](https://www.postgresql.org/download/)
- **Redis** - [Download Redis](https://redis.io/download)
- **Git** - [Download Git](https://git-scm.com/downloads)

## 🔧 Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd DYJ_Signals
```

### 2. Backend Setup

#### Create Virtual Environment

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### Environment Variables

Create a `.env` file in the `backend` directory:

```bash
cp .env.example .env  # If you have an example file
# Or create .env manually
```

Add the following environment variables:

```env
# Django Settings
SECRET_KEY=your-secret-key-here-generate-new-one
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Configuration
DB_NAME=dyj_signals
DB_USER=dyj
DB_PASSWORD=your-database-password
DB_HOST=localhost
DB_PORT=5432

# CORS Settings
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173

# JWT Settings
JWT_SECRET_KEY=your-jwt-secret-key
JWT_ACCESS_TOKEN_LIFETIME=60
JWT_REFRESH_TOKEN_LIFETIME=1440

# Blockchain Settings
TRON_API_KEY=your-tronscan-api-key
USDT_CONTRACT_ADDRESS=TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t
PAYMENT_WALLET_ADDRESS=your-tron-wallet-address

# Telegram Bot Settings
TELEGRAM_BOT_TOKEN=your-telegram-bot-token
TELEGRAM_GROUP_BASIC=https://t.me/+basic_group_invite
TELEGRAM_GROUP_PREMIUM=https://t.me/+premium_group_invite
TELEGRAM_GROUP_ELITE=https://t.me/+elite_group_invite

# Celery/Redis
CELERY_BROKER_URL=redis://localhost:6379/0
```

#### Database Setup

1. **Create PostgreSQL Database and User**

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database and user
CREATE DATABASE dyj_signals;
CREATE USER dyj WITH PASSWORD 'your-password';
ALTER ROLE dyj SET client_encoding TO 'utf8';
ALTER ROLE dyj SET default_transaction_isolation TO 'read committed';
ALTER ROLE dyj SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE dyj_signals TO dyj;

# Grant schema permissions (PostgreSQL 15+)
\c dyj_signals
GRANT ALL ON SCHEMA public TO dyj;
ALTER SCHEMA public OWNER TO dyj;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO dyj;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO dyj;
\q
```

2. **Run Migrations**

```bash
python manage.py makemigrations
python manage.py migrate
```

3. **Create Superuser**

```bash
python manage.py createsuperuser
```

4. **Initialize Default Data**

```bash
python manage.py init_data
```

This command creates:
- Subscription plans (Basic, Premium, Elite)
- Blog categories
- Admin user (if not exists)

### 3. Frontend Setup

#### Install Dependencies

```bash
cd ../frontend
npm install
```

#### Environment Variables

Create a `.env` file in the `frontend` directory (optional):

```env
VITE_API_URL=http://localhost:8000/api
```

If not set, it defaults to `http://localhost:8000/api`.

## 🚀 Running the Project

### Start Redis (Required for Celery)

```bash
# macOS (Homebrew)
brew services start redis

# Linux
redis-server

# Or run in background
redis-server --daemonize yes
```

### Start Backend Server

```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python manage.py runserver
```

The backend will be available at `http://localhost:8000`

### Start Celery Worker (Optional - for async tasks)

```bash
cd backend
source venv/bin/activate
celery -A config worker -l info
```

### Start Frontend Development Server

```bash
cd frontend
npm run dev
```

The frontend will be available at `http://localhost:5173`

## 📁 Project Structure

```
DYJ_Signals/
├── backend/                 # Django backend
│   ├── apps/
│   │   ├── users/          # User management
│   │   ├── subscriptions/  # Subscription & payment logic
│   │   ├── blog/           # Blog system
│   │   └── testimonies/    # Testimonials
│   ├── config/             # Django settings
│   ├── utils/              # Utility functions
│   │   ├── blockchain.py   # Web3/blockchain utilities
│   │   └── telegram.py     # Telegram bot utilities
│   ├── manage.py
│   └── requirements.txt
│
└── frontend/               # React frontend
    ├── src/
    │   ├── components/     # Reusable components
    │   ├── contexts/       # React contexts
    │   ├── pages/          # Page components
    │   ├── services/       # API service functions
    │   └── App.jsx         # Main app component
    ├── package.json
    └── vite.config.js
```

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/register/` - Register new user
- `POST /api/auth/login/` - Login user
- `POST /api/auth/logout/` - Logout user
- `GET /api/auth/profile/` - Get user profile
- `PATCH /api/auth/profile/` - Update user profile
- `POST /api/token/refresh/` - Refresh access token

### Subscriptions
- `GET /api/subscriptions/plans/` - Get all subscription plans
- `GET /api/subscriptions/plans/{slug}/` - Get plan by slug
- `POST /api/subscriptions/payments/create/` - Create payment
- `GET /api/subscriptions/payments/` - Get user payments
- `GET /api/subscriptions/payments/{id}/` - Get payment details
- `POST /api/subscriptions/payments/{id}/verify/` - Verify payment
- `GET /api/subscriptions/subscriptions/` - Get user subscriptions
- `GET /api/subscriptions/subscriptions/active/` - Get active subscription

### Blog
- `GET /api/blog/categories/` - Get blog categories
- `GET /api/blog/posts/` - Get blog posts
- `GET /api/blog/posts/{slug}/` - Get blog post by slug
- `POST /api/blog/posts/{id}/comments/` - Create comment

### Testimonials
- `GET /api/testimonials/` - Get public testimonials
- `POST /api/testimonials/create/` - Create testimonial
- `GET /api/testimonials/my-testimonials/` - Get user testimonials

## 🧪 Testing

### Backend Tests

```bash
cd backend
source venv/bin/activate
python manage.py test
```

### Frontend Tests

```bash
cd frontend
npm test
```

## 🏗️ Building for Production

### Backend

```bash
cd backend
# Set DEBUG=False in .env
# Update ALLOWED_HOSTS
python manage.py collectstatic
```

### Frontend

```bash
cd frontend
npm run build
```

The production build will be in the `frontend/dist` directory.

## 🔒 Security Notes

- Never commit `.env` files to version control
- Use strong, unique `SECRET_KEY` in production
- Set `DEBUG=False` in production
- Configure proper CORS settings for production domain
- Use HTTPS in production
- Keep dependencies updated

## 🐛 Troubleshooting

### Database Connection Issues

- Ensure PostgreSQL is running: `brew services list` (macOS) or `sudo systemctl status postgresql` (Linux)
- Verify database credentials in `.env`
- Check database permissions

### Redis Connection Issues

- Ensure Redis is running: `redis-cli ping` (should return `PONG`)
- Check Redis URL in settings

### CORS Errors

- Verify `CORS_ALLOWED_ORIGINS` in backend `.env` includes your frontend URL
- Check `django-cors-headers` is in `INSTALLED_APPS`

### Port Already in Use

- Backend: Change port with `python manage.py runserver 8001`
- Frontend: Change port in `vite.config.js` or use `npm run dev -- --port 5174`

## 📝 Additional Notes

- The project uses JWT tokens for authentication
- Payments are verified asynchronously via Celery tasks
- Telegram bot automatically sends group invites when subscriptions are activated
- Blog posts support SEO metadata and reading time calculation
- Admin interface available at `/admin/` (requires superuser)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is proprietary and confidential.

## 👥 Support

For issues and questions, please contact the development team.

---

**Happy Coding! 🚀**
