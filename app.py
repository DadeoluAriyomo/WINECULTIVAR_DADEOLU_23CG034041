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
