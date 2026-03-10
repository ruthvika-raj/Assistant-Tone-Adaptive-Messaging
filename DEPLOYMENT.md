# Deployment Guide

Comprehensive deployment instructions for major cloud platforms.

## 🎯 Deployment Checklist

Before deploying:
- [ ] Test locally with `pytest test_api.py`
- [ ] Set `ENVIRONMENT=production` in environment variables
- [ ] Update CORS `allow_origins` to your app domains
- [ ] Have your Anthropic API key ready
- [ ] Consider setting up monitoring (Sentry, DataDog, etc.)

---

## 1. Heroku (Easiest - Recommended for MVP)

### Prerequisites
- Heroku account
- Heroku CLI installed

### Steps

1. **Create `Procfile`** (in project root):
```
web: uvicorn main:app --host=0.0.0.0 --port=${PORT:-8000}
```

2. **Create `runtime.txt`** (specify Python version):
```
python-3.11.0
```

3. **Deploy**:
```bash
# Login to Heroku
heroku login

# Create app
heroku create your-dating-app-api

# Set environment variables
heroku config:set ANTHROPIC_API_KEY=sk-ant-your-key-here
heroku config:set ENVIRONMENT=production

# Deploy
git init
git add .
git commit -m "Initial deployment"
git push heroku main

# Open app
heroku open
```

4. **Test your deployment**:
```bash
curl https://your-dating-app-api.herokuapp.com/api/v1/health
```

### Scaling on Heroku
```bash
# Scale to 2 dynos for high availability
heroku ps:scale web=2

# Use performance dynos for better latency
heroku dyno:type performance-m
```

### Cost Estimate
- **Hobby tier**: $7/month (sufficient for testing)
- **Standard-1X**: $25/month (for production MVP)
- **Performance-M**: $250/month (for scale)

---

## 2. Railway (Modern, Easy)

### Prerequisites
- Railway account
- Railway CLI (optional)

### Method A: Web Deploy (No CLI)

1. Go to [railway.app](https://railway.app)
2. Click "New Project" → "Deploy from GitHub repo"
3. Select your repo
4. Add environment variable: `ANTHROPIC_API_KEY`
5. Railway auto-detects Python and deploys

### Method B: CLI Deploy

```bash
# Install Railway CLI
npm i -g @railway/cli

# Login
railway login

# Initialize project
railway init

# Add environment variable
railway variables set ANTHROPIC_API_KEY=sk-ant-your-key-here

# Deploy
railway up
```

### Cost Estimate
- **Free tier**: $5 credit (good for testing)
- **Developer plan**: $5/month base + usage
- **Team plan**: $20/month base + usage

---

## 3. Render (Good for Production)

### Prerequisites
- Render account

### Steps

1. **Create `render.yaml`** (in project root):
```yaml
services:
  - type: web
    name: dating-app-api
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: ANTHROPIC_API_KEY
        sync: false
      - key: ENVIRONMENT
        value: production
      - key: PYTHON_VERSION
        value: 3.11.0
```

2. **Deploy via Render Dashboard**:
   - Go to [render.com](https://render.com)
   - Click "New +" → "Web Service"
   - Connect your GitHub repo
   - Render auto-deploys from `render.yaml`
   - Add `ANTHROPIC_API_KEY` in environment variables

### Cost Estimate
- **Free tier**: Available (spins down after inactivity)
- **Starter**: $7/month (always on)
- **Standard**: $25/month (recommended for production)

---

## 4. AWS (Full Control, Complex)

### Using AWS Elastic Beanstalk

1. **Install EB CLI**:
```bash
pip install awsebcli
```

2. **Create `.ebextensions/python.config`**:
```yaml
option_settings:
  aws:elasticbeanstalk:container:python:
    WSGIPath: main:app
  aws:elasticbeanstalk:application:environment:
    ANTHROPIC_API_KEY: your-key-here
```

3. **Create `application.py`** (EB expects this name):
```python
from main import app

if __name__ == "__main__":
    app.run()
```

4. **Deploy**:
```bash
# Initialize EB
eb init -p python-3.11 dating-app-api

# Create environment
eb create dating-app-api-env

# Deploy
eb deploy

# Open app
eb open
```

### Using AWS Lambda + API Gateway (Serverless)

1. **Install Mangum** (ASGI adapter for Lambda):
```bash
pip install mangum
```

2. **Create `lambda_handler.py`**:
```python
from mangum import Mangum
from main import app

handler = Mangum(app)
```

3. **Deploy with Serverless Framework or SAM** (complex - see AWS docs)

### Cost Estimate
- **Elastic Beanstalk**: ~$20-50/month (t3.small instance)
- **Lambda**: Pay per request (~$0.20 per 1M requests + LLM costs)

---

## 5. Google Cloud Platform

### Using Cloud Run (Recommended)

1. **Install Google Cloud SDK**

2. **Create `Dockerfile`**:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
```

3. **Deploy**:
```bash
# Build container
gcloud builds submit --tag gcr.io/YOUR-PROJECT-ID/dating-app-api

# Deploy to Cloud Run
gcloud run deploy dating-app-api \
  --image gcr.io/YOUR-PROJECT-ID/dating-app-api \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars ANTHROPIC_API_KEY=sk-ant-your-key-here
```

### Cost Estimate
- **Free tier**: 2M requests/month free
- **After free tier**: ~$0.30 per 1M requests

---

## 6. Azure

### Using Azure App Service

1. **Install Azure CLI**

2. **Create App Service**:
```bash
# Create resource group
az group create --name dating-app-rg --location eastus

# Create app service plan
az appservice plan create \
  --name dating-app-plan \
  --resource-group dating-app-rg \
  --sku B1 \
  --is-linux

# Create web app
az webapp create \
  --resource-group dating-app-rg \
  --plan dating-app-plan \
  --name dating-app-api \
  --runtime "PYTHON|3.11"

# Set environment variables
az webapp config appsettings set \
  --resource-group dating-app-rg \
  --name dating-app-api \
  --settings ANTHROPIC_API_KEY=sk-ant-your-key-here

# Deploy
az webapp up --name dating-app-api
```

### Cost Estimate
- **Basic B1**: ~$13/month
- **Standard S1**: ~$70/month

---

## 🔧 Production Configuration Tweaks

### 1. Update CORS for Production

In `main.py`, change:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change this!
    ...
)
```

To:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://yourdatingapp.com",
        "https://api.yourdatingapp.com"
    ],
    ...
)
```

### 2. Add Health Check Monitoring

Use services like:
- **UptimeRobot** (free, simple)
- **Pingdom** (paid, comprehensive)
- **Datadog** (paid, full observability)

Configure to ping: `https://your-api.com/api/v1/health`

### 3. Set Up Error Tracking

Add Sentry:
```bash
pip install sentry-sdk
```

In `main.py`:
```python
import sentry_sdk

sentry_sdk.init(
    dsn="your-sentry-dsn",
    environment=os.environ.get("ENVIRONMENT", "development"),
)
```

### 4. Enable Request Logging

Add middleware in `main.py`:
```python
import logging
import time

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time
    
    logger.info(
        f"{request.method} {request.url.path} - "
        f"Status: {response.status_code} - "
        f"Duration: {duration:.2f}s"
    )
    
    return response
```

---

## 🚨 Common Deployment Issues

### Issue: "Module not found" errors
**Solution**: Make sure `requirements.txt` is in root directory and all dependencies are listed.

### Issue: Port binding errors
**Solution**: Make sure your app listens on `0.0.0.0` and uses the `PORT` environment variable:
```python
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
```

### Issue: API returns 502/504 errors
**Solution**: Increase timeout limits in your platform settings. LLM calls can take 1-3 seconds.

### Issue: CORS errors from mobile app
**Solution**: Make sure `allow_origins` includes your app's domain and the request includes proper headers.

---

## 📊 Post-Deployment Checklist

After deploying:
- [ ] Test `/api/v1/health` endpoint
- [ ] Test rewrite endpoints with cURL
- [ ] Verify CORS works from mobile app
- [ ] Set up monitoring/alerting
- [ ] Monitor error rates in first 24 hours
- [ ] Check latency metrics (should be < 3s p95)
- [ ] Verify API costs are as expected

---

## 🎯 Recommended Path for Your Use Case

Given your priorities (Quality > Speed > Latency > Cost):

**For MVP Testing (Next 2 weeks):**
→ Use **Heroku Hobby** ($7/month)
- Easiest deployment
- Fast to iterate
- Good for testing with small user base

**For Production Launch:**
→ Use **Render Standard** ($25/month)
- Reliable uptime
- Easy scaling
- Good performance
- Lower cost than AWS/GCP for low-medium traffic

**For Scale (>100K messages/day):**
→ Migrate to **GCP Cloud Run** or **AWS Lambda**
- Auto-scaling
- Pay per use
- Lower costs at high volume

---

## 💡 Pro Tips

1. **Start simple**: Heroku or Render for MVP, migrate later if needed
2. **Monitor from day 1**: Add Sentry and uptime monitoring immediately
3. **Test in production**: Always test your deployed API before announcing to users
4. **Keep costs low**: Start with cheapest tier, scale up only when needed
5. **Document your API**: Keep `/docs` endpoint public for your mobile developers

Good luck with your deployment! 🚀
