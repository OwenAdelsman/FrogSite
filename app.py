from flask import Flask, render_template, request, redirect, url_for
app = Flask(__name__)
app.secret_key = 'top-secret'
@app.route('/')
def index():
    return redirect(url_for('profile'))
@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        quan = request.form.get('quan', '').strip()
        comments = request.form.get('comments', '').strip()
        fop = request.form.get('fop', '').strip()
        servitude = request.form.get('servitude') == "yes" # True if checked

        # Validation
        if not name or not email or not quan or not fop:
            error = "Please fill in all required fields"
            return render_template('profileForm.html', error=error)
        
        return render_template(
        'profileSuccess.html',
        name=name,
        email=email,
        quan=quan,
        comments=comments,
        fop=fop,
        servitude=servitude
    )
    return render_template('profileForm.html')

@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if request.method == 'POST':
        rating = request.form.get('rating', '').strip()
        feedback = request.form.get('feedback', '').strip()
        favoriteFrog = request.form.get('favoriteFrog', '').strip()
        if not rating:
            error = "Please provide a rating"
            return render_template('feedbackForm.html', error=error)
        return render_template(
        'feedbackSuccess.html',
        rating=rating,
        feedback=feedback,
        favoriteFrog=favoriteFrog
    )
    return render_template('feedbackForm.html')