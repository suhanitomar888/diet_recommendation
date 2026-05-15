from flask import Flask, render_template, request, jsonify, redirect, url_for
from dotenv import load_dotenv
import google.generativeai as genai
import os
import requests

# Load environment variables from .env
load_dotenv()

# Configure Google Gemini API
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
gemini_model = genai.GenerativeModel("gemini-1.5-flash")

# Get Spoonacular API key from environment variables
SPOONACULAR_API_KEY = os.getenv("SPOONACULAR_API_KEY")

# Initialize Flask app
app = Flask(__name__)

# --- Project Flow Routes ---

# Home route: the starting point of the application
@app.route('/')
def home():
    return render_template('login.html')

# Handle form submission from login.html and redirect to user info
@app.route('/login', methods=['POST'])
def login():
    # In a real app, you would validate the username/password here.
    # For now, we'll just redirect to the user info page.
    return redirect(url_for('user_info_page'))

# Display the user info form
@app.route('/user_info_page')
def user_info_page():
    return render_template('userInfo.html')

# Handle form submission from userInfo.html and redirect to diet planner
@app.route('/submit_user_info', methods=['POST'])
def submit_user_info():
    # In a real app, you would save this data to a database.
    # For now, we'll just redirect to the diet planner page.
    return redirect(url_for('diet_planner'))

# --- Diet Planner & Chatbot Routes ---

@app.route('/diet_planner')
def diet_planner():
    return render_template('dietPlanner.html')

@app.route('/chatbot/')
def chatbot():
    return render_template('chatbot.html')

# --- API Routes ---

# Route to get diet plan from Spoonacular API
@app.route('/get_diet_plan', methods=['POST'])
def get_diet_plan():
    data = request.json
    meals = data.get('meals')
    goal = data.get('goal')

    if not meals or not goal:
        return jsonify({"error": "Missing meals or goal"}), 400

    target_calories = 2000 # Default

    if goal == "weight loss":
        target_calories = 1500
    elif goal == "weight gain":
        target_calories = 2500

    url = f"https://api.spoonacular.com/mealplanner/generate?apiKey={SPOONACULAR_API_KEY}&timeFrame=day&targetCalories={target_calories}"

    try:
        response = requests.get(url)
        response.raise_for_status() # Raise an exception for bad status codes
        return jsonify(response.json())
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Failed to fetch data from Spoonacular: {e}"}), 500

# Chatbot API route
@app.route('/chat', methods=['POST'])
def chat():
    user_msg = request.json.get('message')
    if not user_msg:
        return jsonify({"error": "No input provided"}), 400

    try:
        gemini_response = gemini_model.generate_content(user_msg)
        return jsonify({"reply": gemini_response.text})
    except Exception as e:
        # Log the error to the terminal
        print(f"Error during Gemini API call: {e}")
        return jsonify({"error": f"Failed to generate response: {e}"}), 500

# Run the app
if __name__ == "__main__":
    app.run(debug=True)
