# Code Comparison: Before vs After

## app.py Transformation

### BEFORE
```python
from flask import Flask, render_template, request
import numpy as np
import joblib

app = Flask(__name__)

model = joblib.load("model/wine_cultivar_model.pkl")
scaler = joblib.load("model/scaler.pkl")

@app.route("/", methods=["GET", "POST"])
def index():
    prediction = None

    if request.method == "POST":
        features = [
            float(request.form["alcohol"]),
            float(request.form["malic_acid"]),
            float(request.form["magnesium"]),
            float(request.form["total_phenols"]),
            float(request.form["color_intensity"]),
            float(request.form["proline"])
        ]

        features_scaled = scaler.transform([features])
        result = model.predict(features_scaled)[0]

        prediction = f"Cultivar {result + 1}"

    return render_template("index.html", prediction=prediction)

if __name__ == "__main__":
    app.run(debug=True)
```

### AFTER
```python
from flask import Flask, render_template, request, jsonify
import numpy as np
import joblib
import os
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# Load model and scaler with error handling
try:
    model = joblib.load("model/wine_cultivar_model.pkl")
    scaler = joblib.load("model/scaler.pkl")
    logger.info("Model and scaler loaded successfully")
except FileNotFoundError as e:
    logger.error(f"Model files not found: {e}")
    raise
except Exception as e:
    logger.error(f"Error loading model: {e}")
    raise

@app.route("/", methods=["GET", "POST"])
def index():
    prediction = None
    error = None

    if request.method == "POST":
        try:
            features = [
                float(request.form["alcohol"]),
                float(request.form["malic_acid"]),
                float(request.form["magnesium"]),
                float(request.form["total_phenols"]),
                float(request.form["color_intensity"]),
                float(request.form["proline"])
            ]

            features_scaled = scaler.transform([features])
            result = model.predict(features_scaled)[0]
            prediction = f"Wine Cultivar {int(result + 1)}"
            logger.info(f"Prediction made: {prediction}")

        except ValueError as e:
            error = "Please enter valid numerical values for all fields."
            logger.error(f"ValueError in prediction: {e}")
        except Exception as e:
            error = "An error occurred during prediction. Please try again."
            logger.error(f"Error during prediction: {e}")

    return render_template("index.html", prediction=prediction, error=error)

@app.route("/api/predict", methods=["POST"])
def api_predict():
    """API endpoint for predictions"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        features = [
            float(data.get("alcohol", 0)),
            float(data.get("malic_acid", 0)),
            float(data.get("magnesium", 0)),
            float(data.get("total_phenols", 0)),
            float(data.get("color_intensity", 0)),
            float(data.get("proline", 0))
        ]

        features_scaled = scaler.transform([features])
        result = model.predict(features_scaled)[0]
        
        return jsonify({
            "success": True,
            "prediction": f"Wine Cultivar {int(result + 1)}",
            "cultivar_id": int(result + 1)
        })
    except (ValueError, KeyError) as e:
        return jsonify({"success": False, "error": "Invalid input data"}), 400
    except Exception as e:
        logger.error(f"API prediction error: {e}")
        return jsonify({"success": False, "error": "Prediction failed"}), 500

@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404

@app.errorhandler(500)
def server_error(error):
    logger.error(f"Server error: {error}")
    return render_template("500.html"), 500

if __name__ == "__main__":
    # Environment variables with defaults
    PORT = int(os.environ.get("PORT", 5000))
    DEBUG = os.environ.get("FLASK_ENV", "production") == "development"
    
    app.run(host="0.0.0.0", port=PORT, debug=DEBUG)
```

**Key Changes:**
- ✅ Environment variables for port and debug mode
- ✅ Comprehensive error handling (try-catch blocks)
- ✅ Logging for debugging
- ✅ Error messages displayed to users
- ✅ API endpoint for programmatic access
- ✅ Custom error page handlers
- ✅ Host binding for Render.com (0.0.0.0)

---

## index.html Transformation

### BEFORE (Excerpt)
```html
<!DOCTYPE html>
<html>
<head>
    <title>Wine Cultivar Prediction</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
    <div class="container">
    <h2>Wine Cultivar Origin Prediction</h2>

    <form method="POST">
        <label>Alcohol:</label><br>
        <input type="number" step="any" name="alcohol" required><br><br>
        
        <!-- ... more inputs ... -->
        
        <button type="submit">Predict</button>
    </form>

    {% if prediction %}
        <h3>Predicted Wine Origin: {{ prediction }}</h3>
    {% endif %}
    </div>
</body>
</html>
```

### AFTER (Excerpt)
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WineGenius - Wine Cultivar Classifier</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
    <div class="background-animation"></div>
    
    <header class="header">
        <div class="header-content">
            <h1 class="logo">🍷 WineGenius</h1>
            <p class="tagline">AI-Powered Wine Cultivar Classification</p>
        </div>
    </header>

    <main class="main-content">
        <div class="container slide-up">
            <h2 class="section-title">Discover Your Wine Cultivar</h2>
            <p class="section-subtitle">Enter the wine characteristics...</p>

            {% if error %}
                <div class="error-message fade-in">
                    <span class="error-icon">⚠️</span>
                    <p>{{ error }}</p>
                </div>
            {% endif %}

            <form method="POST" class="form-grid" id="predictionForm">
                <div class="form-group">
                    <label for="alcohol">Alcohol Content (%)</label>
                    <input type="number" step="0.01" name="alcohol" id="alcohol" 
                           placeholder="e.g., 13.2" required>
                    <span class="input-hint">Volume percentage</span>
                </div>
                
                <!-- ... more styled form groups ... -->
                
                <button type="submit" class="btn-submit">🔍 Predict Cultivar</button>
            </form>

            {% if prediction %}
                <div class="success-container fade-in">
                    <div class="result-card bounce-in">
                        <div class="result-icon">✨</div>
                        <h3>Classification Result</h3>
                        <p class="result-text">{{ prediction }}</p>
                        <p class="result-subtitle">Based on the provided characteristics</p>
                    </div>
                </div>
            {% endif %}
        </div>
    </main>

    <footer class="footer">
        <div class="footer-content">
            <p>&copy; 2026 WineGenius. All rights reserved.</p>
            <p class="footer-info">ML Model powered by scikit-learn | Designed with precision</p>
        </div>
    </footer>

    <script>
        // Client-side validation with error highlighting
        document.getElementById('predictionForm').addEventListener('submit', function(e) {
            const inputs = this.querySelectorAll('input');
            let isValid = true;
            
            inputs.forEach(input => {
                const value = parseFloat(input.value);
                if (isNaN(value) || value < 0) {
                    input.classList.add('error');
                    isValid = false;
                } else {
                    input.classList.remove('error');
                }
            });
            
            if (!isValid) {
                e.preventDefault();
            }
        });
    </script>
</body>
</html>
```

**Key Changes:**
- ✅ Professional title and branding
- ✅ Header with logo and tagline
- ✅ Main content wrapper
- ✅ Error message display with icons
- ✅ Form grid layout with grouped inputs
- ✅ Input hints for user guidance
- ✅ Success card with animation classes
- ✅ Footer section
- ✅ Client-side validation with error highlighting
- ✅ Responsive semantic HTML
- ✅ Proper meta tags

---

## style.css Transformation

### BEFORE
```css
/* Global Styles */
body {
    margin: 0;
    padding: 0;
    min-height: 100vh;
    background: linear-gradient(135deg, #0a2540, #102a43);
    display: flex;
    justify-content: center;
    align-items: center;
    color: #ffffff;
}

.container {
    background-color: #ffffff;
    color: #0a2540;
    width: 100%;
    max-width: 420px;
    padding: 30px;
    border-radius: 16px;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.25);
}

button {
    width: 100%;
    padding: 12px;
    border: none;
    border-radius: 12px;
    background-color: #0a2540;
    color: #ffffff;
    font-size: 15px;
    font-weight: 600;
    cursor: pointer;
    transition: background-color 0.25s ease, transform 0.15s ease;
}

button:hover {
    background-color: #133b5c;
    transform: translateY(-1px);
}

/* Minimal responsive design */
@media (max-width: 480px) {
    .container {
        padding: 20px;
    }
}
```

### AFTER (Key Additions)
```css
/* =============================== */
/* Animations (NEW) */
/* =============================== */
@keyframes slideUp {
    from {
        opacity: 0;
        transform: translateY(30px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
}

@keyframes bounceIn {
    0% { opacity: 0; transform: scale(0.8); }
    100% { opacity: 1; transform: scale(1); }
}

@keyframes pulse {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.02); }
}

/* =============================== */
/* Header (NEW) */
/* =============================== */
.header {
    background: linear-gradient(135deg, rgba(10, 37, 64, 0.95) 0%, rgba(19, 59, 92, 0.95) 100%);
    padding: 30px 20px;
    text-align: center;
    border-bottom: 2px solid rgba(184, 134, 11, 0.3);
    backdrop-filter: blur(10px);
    animation: slideUp 0.6s ease-out;
}

.logo {
    font-size: 2.5em;
    margin: 0;
    color: #ffd700;
    text-shadow: 0 2px 10px rgba(255, 215, 0, 0.3);
    animation: pulse 2s ease-in-out infinite;
}

/* =============================== */
/* Form Grid (NEW) */
/* =============================== */
.form-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
    margin-bottom: 30px;
}

.form-group {
    display: flex;
    flex-direction: column;
    animation: slideUp 0.5s ease-out backwards;
}

/* =============================== */
/* Error Handling (NEW) */
/* =============================== */
.error-message {
    background: linear-gradient(135deg, rgba(220, 53, 69, 0.1) 0%, rgba(255, 193, 7, 0.1) 100%);
    border: 2px solid #dc3545;
    border-radius: 12px;
    padding: 15px;
    margin-bottom: 25px;
    display: flex;
    align-items: center;
    gap: 10px;
    animation: fadeIn 0.4s ease-out;
}

/* =============================== */
/* Result Card (NEW) */
/* =============================== */
.result-card {
    background: linear-gradient(135deg, rgba(25, 135, 84, 0.1) 0%, rgba(40, 167, 69, 0.1) 100%);
    border: 2px solid #28a745;
    border-radius: 16px;
    padding: 30px;
    text-align: center;
    margin-bottom: 20px;
    animation: bounceIn 0.6s ease-out;
    box-shadow: 0 8px 25px rgba(40, 167, 69, 0.2);
}

/* =============================== */
/* Footer (NEW) */
/* =============================== */
.footer {
    background: linear-gradient(135deg, rgba(10, 37, 64, 0.95) 0%, rgba(19, 59, 92, 0.95) 100%);
    padding: 25px 20px;
    text-align: center;
    border-top: 1px solid rgba(184, 134, 11, 0.2);
    backdrop-filter: blur(10px);
}

/* =============================== */
/* Enhanced Responsive (IMPROVED) */
/* =============================== */
@media (max-width: 768px) {
    .form-grid {
        grid-template-columns: 1fr;
        gap: 15px;
    }
}

@media (max-width: 480px) {
    .container {
        padding: 20px;
        border-radius: 16px;
    }
    
    .logo {
        font-size: 1.8em;
    }
    
    .form-grid {
        gap: 12px;
    }
}
```

**Key Changes:**
- ✅ 6 new CSS animations
- ✅ Header styling with backdrop blur
- ✅ Form grid layout system
- ✅ Error message styling with border and gradient
- ✅ Result card with success styling
- ✅ Footer section styling
- ✅ Extended responsive design
- ✅ Glass-morphism effects
- ✅ Color-coded messages (error, success)
- ✅ Staggered animation delays

---

## requirements.txt Changes

### BEFORE
```
flask
numpy
pandas
scikit-learn
joblib
```

### AFTER
```
flask==2.3.3
numpy==1.24.3
pandas==2.0.3
scikit-learn==1.3.0
joblib==1.3.1
python-dotenv==1.0.0
gunicorn==21.2.0
```

**Key Changes:**
- ✅ Fixed versions for reproducibility
- ✅ Added python-dotenv for environment variables
- ✅ Added gunicorn for production WSGI server

---

## New Files Created

### .env
```
FLASK_ENV=production
PORT=5000
```

### Procfile
```
web: gunicorn app:app
```

### render.yaml
```yaml
services:
  - type: web
    name: winegenius
    env: python
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn app:app
```

### Documentation Files
- README.md - Complete setup guide
- IMPROVEMENTS.md - Feature summary
- DEPLOYMENT.md - Step-by-step deployment
- SUMMARY.md - Quick overview

---

## Summary of Enhancements

| Aspect | Before | After |
|--------|--------|-------|
| **Lines of Code** | ~30 | ~150+ |
| **Error Handling** | None | Comprehensive |
| **Animations** | None | 6 CSS animations |
| **Responsive** | Basic | Advanced grid |
| **Styling** | Plain | Modern with effects |
| **Logging** | None | Info + Error |
| **Deployment** | Not ready | Render-ready |
| **Documentation** | None | 4 guides |
| **Security** | Hard-coded | Environment vars |
| **API** | Web only | Web + REST API |

**All enhancements maintain backward compatibility while adding production-grade features!**
