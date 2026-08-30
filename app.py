from flask import Flask, render_template, request, redirect, url_for, session
from sqlalchemy import text
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
from cs50 import SQL
import os
import fitz
from gemini import generate_flashcards, generate_summary, generate_quiz, generate_ai_loop
import markdown

# my own helper function to extract text from PDF
from helpers import extract_pdf_text, check_database_exists, create_database

app = Flask(__name__)

# Define the name of the folder where uploaded files will be stored
UPLOAD_FOLDER = 'uploads'

# Save this path into Flask's global configuration dictionary
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Required to use session encryption safely
app.secret_key = 'your_super_secret_key_here'

# Check if the database exists, and if not, create it and the users table
if not check_database_exists("database.db"):
    create_database("database.db")

db = SQL("sqlite:///database.db")

USER_DATA = {
    "email": "admin@example.com",
    "password": generate_password_hash("secretpassword")
}


@app.route("/")
def home():
    
    return render_template("index.html")

# ==========================================
# register, login/logout routes
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    # Handle form submission
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")

        # Check if all required fields are filled
        if not username or not email or not password:
            return "All fields are required", 400

        # Secure the password by hashing it
        hashed_password = generate_password_hash(password)

        try:
            # Insert user data into SQLite database
            db.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                username, email, hashed_password
            )
            # Redirect to login page after successful registration
            return redirect(url_for("login"))
            
        except Exception as e:
            # This catches errors like a duplicate email since email is marked UNIQUE
            return "Email already registered or registration failed", 400

    # If request is GET, show the registration form
    return render_template("register.html")


# Login route
@app.route("/login", methods=["GET", "POST"])
def login():
    # Check if the user is submitting the form (POST request)
    if request.method == "POST":

        # Extract credentials from the HTML form data
        email = request.form.get("email")
        password = request.form.get("password")

        # check if it's blank
        if not email or not password:
            return "Email and password cannot be blank", 400

        # check if the user exists in the database
        user = db.execute("SELECT * FROM users WHERE email = ?", email)

        # check if the user exists in the database
        if not user:
            return "Invalid email or password", 400
        
        # Validate credentials against the simple database (USER_DATA)
        if not check_password_hash(user[0]["password_hash"], password):

            # Return an error message if the credentials don't match
            return "Invalid email or password", 400

        # Store email in the session to keep the user logged in 
        session["user_id"] = user[0]["id"]    

        # Redirect the user to the home page after a successful login
        return redirect(url_for("home"))

    # If the request is GET, just render the login page normally
    return render_template("login.html")


# make the username appear
@app.context_processor    # "context_processor" is a Flask feature that allows you to inject variables into the context of all templates rendered by the application.
def inject_user():

    if "user_id" in session:

        user = db.execute(
            "SELECT username FROM users WHERE id = ?",
            session["user_id"]
        )

        # if the user exists in the database ...
        if user:
            
            # return the username to be injected into the template context
            return {"current_user": user[0]}

        # Delete the user_id from the session if the user does not exist in the database
        session.pop("user_id", None)

    return {"current_user": None}


@app.route("/logout")
def logout():

    # Clear the session to log the user out, while keeping the session cookie intact for future use
    session.pop("user_id", None)

    return redirect(url_for("home"))

# ==========================================
# summary route
# ==========================================

@app.route("/summary", methods=["GET", "POST"])
def summary():

    if "user_id" not in session:
        return redirect(url_for("login"))

    # Check if the 'pdf' key exists in the uploaded files dictionary
    if request.method == "POST":
        if "pdf" not in request.files:
            return redirect("/summary")

        # Get the file object from the request
        file = request.files["pdf"]

        # Check if the user submitted an empty form without selecting a file
        if file.filename == "":
            return redirect("/summary")

        # Security check: Ensure the file extension is strictly '.pdf'
        if not file.filename.lower().endswith(".pdf"):
            return "Only PDF files are allowed." 

        # Clean the filename to prevent directory traversal attacks
        filename = secure_filename(file.filename)

        # Save the file to the designated uploads folder
        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"],
            filename
        )
        file.save(filepath)
        
        try:
            # Extract text from the uploaded PDF using the helper function
            text = extract_pdf_text(filepath)

            # make our gemini API summarize the extracted text
            summary = generate_summary(text)
        
        finally:
            if os.path.exists(filepath):
                os.remove(filepath)  # remove the uploaded PDF file after processing to save space

        # Defensive check to catch if it's still None for some reason
        if summary is None:
            summary = "Error: Technical issue generating summary."

        # send it to the summary_result.html page to display the summary in a user-friendly format
        summary_html = markdown.markdown(summary)  # using markdown Library to convert the summary text into HTML format for better display

        # return the summary page instead of the text page
        return render_template(
            "summary_result.html",
            summary=summary_html
        )
    
    # If the request is GET, just render the summary page normally
    return render_template("summary.html")

# ==========================================
# quiz routes
# ==========================================

# same as summary route but for quiz generation
@app.route("/quiz", methods=["GET", "POST"])
def quiz():

    if "user_id" not in session:
        return redirect(url_for("login"))
    
    if request.method == "POST":
        if "pdf" not in request.files:
            return redirect("/summary")

        file = request.files["pdf"]
        
        if file.filename == "":
            return redirect("/summary")

        if not file.filename.lower().endswith(".pdf"):
            return "Only PDF files are allowed." 

        filename = secure_filename(file.filename)

        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"],
            filename
        )
        file.save(filepath)
        
        try:
            
            text = extract_pdf_text(filepath)

            # make it for quiz instead of summary
            quiz = generate_quiz(text)

            # save the quiz in the session for later use
            session["quiz"] = quiz
            session["current_question"] = 0
            session["score"] = 0
        
        finally:
            if os.path.exists(filepath):
                os.remove(filepath)  

        # Defensive check to catch if it's still None for some reason
        if quiz is None:
            quiz = "Error: Technical issue generating quiz."

        # return the quiz page instead of the text page
        return redirect("/quiz/question")

    return render_template("quiz.html")


# a new route to display each quiz question one at a time
@app.route("/quiz/question")
def quiz_question():

    if "user_id" not in session:
        return redirect(url_for("login"))

    quiz = session.get("quiz")
    current = session.get("current_question", 0)

    question = quiz[current]

    return render_template(
        "quiz_question.html",
        question=question,
        current=current,
        total=len(quiz)
    )


# to show the answer page after the user submits an answer
@app.route("/quiz/answer", methods=["POST"])
def quiz_answer():

    if "user_id" not in session:
        return redirect(url_for("login"))

    quiz = session.get("quiz")
    current = session.get("current_question", 0)
    score = session.get("score", 0)

    question = quiz[current]

    user_answer = request.form.get("answer")

    correct = user_answer == question["answer"]

    if correct:
        score += 1

    session["score"] = score

    return render_template(
        "quiz_feedback.html",
        question=question,
        correct=correct,
        user_answer=user_answer,
        current=current,
        total=len(quiz)
    )


# after the answer page, we send user to next question
@app.route("/quiz/next", methods=["POST"])
def quiz_next():
        
    if "user_id" not in session:
        return redirect(url_for("login"))

    current = session.get("current_question", 0)

    current += 1

    session["current_question"] = current

    if current >= len(session["quiz"]):

        return redirect("/quiz/result")

    return redirect("/quiz/question")


# after the user finish we show the result page
@app.route("/quiz/result")
def quiz_result():
        
    if "user_id" not in session:
        return redirect(url_for("login"))

    score = session["score"]
    total = len(session["quiz"])

    percentage = round(score / total * 100)

    # cleaning up the session data after the quiz is completed
    session.pop("quiz", None)
    session.pop("current_question", None)
    session.pop("score", None)

    return render_template(
        "quiz_result.html",
        score=score,
        total=total,
        percentage=percentage
    )

# ==========================================
# flashcards routes
# ==========================================

# same as summary route but for flashcards generation
@app.route("/flashcards", methods=["GET", "POST"])
def flashcards():
        
    if "user_id" not in session:
        return redirect(url_for("login"))
    
    if request.method == "POST":
        if "pdf" not in request.files:
            return redirect("/flashcards")

        file = request.files["pdf"]
        
        if file.filename == "":
            return redirect("/flashcards")
        
        if not file.filename.lower().endswith(".pdf"):
            return "Only PDF files are allowed." 

        filename = secure_filename(file.filename)
        
        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"],
            filename
        )
        file.save(filepath)
        
        try:
            
            text = extract_pdf_text(filepath)
            
            flashcards = generate_flashcards(text)
        
        finally:
            if os.path.exists(filepath):
                os.remove(filepath)  # remove the uploaded PDF file after processing to save space

        # Defensive check to catch if it's still None for some reason
        if flashcards is None:
            flashcards = "Error: Technical issue generating flashcards."

        # return the flashcards page instead of the text page
        return render_template(
            "flashcards_result.html",
            flashcards=flashcards
        )
    
    # If the request is GET, just render the flashcards page normally
    return render_template("flashcards.html")

# ==========================================
# AI Learning Loop routes
# ==========================================

@app.route("/Learning_Loop", methods=["GET", "POST"]) 
def learning_loop():
    if "user_id" not in session:
        return redirect(url_for("login"))
    
    if request.method == "POST":
        if "pdf" not in request.files:
            return redirect("/Learning_Loop")
        
        file = request.files["pdf"]
        if file.filename == "":
            return redirect("/Learning_Loop")
            
        loop_count = request.form.get("loop_count", 5)  # take the question from the form 
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)
        
        try:
            text = extract_pdf_text(filepath)
            loop_data = generate_ai_loop(text, loop_count)
            
            # to begin the loop in session 
            session["loop_questions"] = loop_data
            session["current_loop_index"] = 0
            
        finally:
            if os.path.exists(filepath):
                os.remove(filepath)
                
        return redirect("/loop/question")

    return render_template("learning_loop.html")


# show current question in the loop
@app.route("/loop/question")
def loop_question():
    if "user_id" not in session:
        return redirect(url_for("login"))

    loop_data = session.get("loop_questions")
    current = session.get("current_loop_question", 0)

    question = loop_data[current]

    return render_template(
        "learning_loop_question.html",
        question=question,
        current=current,
        total=len(loop_data)
    )


# take the anser from the user and show feedback
@app.route("/loop/answer", methods=["POST"])
def loop_answer():
    if "user_id" not in session:
        return redirect(url_for("login"))

    loop_data = session.get("loop_questions")
    current = session.get("current_loop_question", 0)
    score = session.get("loop_score", 0)

    question = loop_data[current]
    user_answer = request.form.get("answer")

    correct = user_answer == question["answer"]

    if correct:
        score += 1

    session["loop_score"] = score

    return render_template(
        "learning_loop_feedback.html",
        question=question,
        correct=correct,
        user_answer=user_answer,
        current=current,
        total=len(loop_data)
    )


# move to next page in the loop
@app.route("/loop/next", methods=["POST"])
def loop_next():
    if "user_id" not in session:
        return redirect(url_for("login"))

    current = session.get("current_loop_question", 0)
    current += 1
    session["current_loop_question"] = current

    if current >= len(session["loop_questions"]):
        return redirect("/loop/result")

    return redirect("/loop/question")


# show the result page after the loop is finished
@app.route("/loop/result")
def loop_result():
    if "user_id" not in session:
        return redirect(url_for("login"))

    score = session.get("loop_score", 0)
    total = len(session.get("loop_questions", []))

    percentage = round(score / total * 100) if total > 0 else 0

    # clean the loop after finishing
    session.pop("loop_questions", None)
    session.pop("current_loop_question", None)
    session.pop("loop_score", None)

    return render_template(
        "learning_loop_result.html",
        score=score,
        total=total,
        percentage=percentage
    )


if __name__ == "__main__":
    app.run(debug=True)