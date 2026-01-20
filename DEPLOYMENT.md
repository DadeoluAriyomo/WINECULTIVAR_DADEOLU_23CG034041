# Render.com Deployment Checklist

## Pre-Deployment

- [ ] All code committed to GitHub
- [ ] README.md present with instructions
- [ ] Procfile configured correctly
- [ ] render.yaml created
- [ ] requirements.txt has fixed versions
- [ ] .gitignore includes .env and __pycache__
- [ ] Model files (wine_cultivar_model.pkl, scaler.pkl) in model/
- [ ] Local testing successful

## Render.com Dashboard Setup

1. **Create Account**
   - [ ] Sign up at render.com
   - [ ] Connect GitHub account
   - [ ] Authorize repository access

2. **Create Web Service**
   - [ ] Click "New +" → "Web Service"
   - [ ] Select repository
   - [ ] Choose branch (main/master)

3. **Configuration**
   - [ ] **Name:** winegenius
   - [ ] **Environment:** Python 3
   - [ ] **Build Command:** `pip install -r requirements.txt`
   - [ ] **Start Command:** `gunicorn app:app`
   - [ ] **Region:** Select closest region

4. **Environment Variables**
   - [ ] Add `FLASK_ENV` = `production`
   - [ ] Add `PORT` = `5000` (optional, Render provides)

## Deployment

- [ ] Click "Deploy" button
- [ ] Monitor build logs (3-5 minutes typical)
- [ ] Check deployment status is "Live"

## Post-Deployment Testing

- [ ] Visit: `https://winegenius-xxxx.onrender.com`
- [ ] [ ] Test form submission
- [ ] [ ] Verify prediction works
- [ ] [ ] Check responsive design on mobile
- [ ] [ ] Test error handling
- [ ] [ ] Verify footer displays
- [ ] [ ] Check animations smooth
- [ ] [ ] Test /api/predict endpoint

## Troubleshooting

### Build Fails
- Check requirements.txt for syntax errors
- Ensure all dependencies are pip-installable
- View full build logs in Render dashboard

### App Won't Start
- Verify Procfile syntax: `web: gunicorn app:app`
- Check model files exist in model/ folder
- Review deployment logs for errors

### 404 on API Endpoint
- Ensure Flask app has `/api/predict` route
- Check method is POST
- Verify JSON payload in request

### Slow Performance
- Check if using free tier (may have slower resources)
- Monitor CPU usage in Render dashboard
- Consider upgrading to paid plan

## Monitoring

### Logs
- Access via Render Dashboard → Logs
- Search for errors or warnings
- Monitor for common issues

### Metrics
- View requests per minute
- Check response times
- Monitor CPU and memory usage

## Scaling (When Needed)

- Upgrade from free to paid plan for:
  - Always-on deployment
  - Faster machines
  - Custom domains
  - Better performance

## Custom Domain (Optional)

1. In Render Dashboard → Settings
2. Add custom domain
3. Update DNS records
4. SSL auto-configured

## Maintenance

- [ ] Weekly log review
- [ ] Monitor error rates
- [ ] Check model prediction quality
- [ ] Keep dependencies updated
- [ ] Test new features locally first

## Useful Commands

### Local Testing Before Deploy
```bash
# Install dependencies
pip install -r requirements.txt

# Test with gunicorn
gunicorn app:app --bind 0.0.0.0:5000

# Run Flask dev server
python app.py
```

### Check Logs After Deploy
```bash
# View build logs
# Available in Render Dashboard

# Test deployed app
curl https://winegenius-xxxx.onrender.com/
```

## Support Resources

- **Render Docs:** https://render.com/docs
- **Flask Docs:** https://flask.palletsprojects.com
- **Gunicorn Docs:** https://gunicorn.org
- **GitHub Issues:** Check repository issues

---

**✅ Your app is ready for production deployment!**
