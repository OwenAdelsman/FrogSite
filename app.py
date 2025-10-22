from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

app = Flask(__name__)

app.secret_key = 'top-secret'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///frogslist.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    quan = db.Column(db.Integer, nullable=False)
    comments = db.Column(db.Text)
    fop = db.Column(db.String(50), nullable=False)
    servitude = db.Column(db.Boolean, default = False)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))


class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    favoriteFrog = db.Column(db.Text)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))


with app.app_context():
    db.create_all()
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
        
        try:
            new_profile = Profile(
                name=name,
                email=email,
                quan=int(quan),
                comments=comments,
                fop=fop,
                servitude=servitude
            )
            db.session.add(new_profile)
            db.session.commit()
        except Exception as e:
            db.session.rollback() 
            print(f"An error occurred: {e}")
            error = "An error occurred while saving your profile. Please try again."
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
    method = request.form.get('requestMethod', '')

    if request.method == 'POST':
        rating = request.form.get('rating', '').strip()
        comment_text = request.form.get('comment', '').strip()
        favoriteFrog = request.form.get('favoriteFrog', '').strip()
        if not rating:
            error = "Please provide a rating"
            return render_template('feedbackForm.html', error=error)
        
        try:
            new_feedback = Feedback(
                rating=int(rating),
                comment=comment_text,
                favoriteFrog=favoriteFrog
            )
            db.session.add(new_feedback)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            error = "An error occurred while saving your feedback. Please try again."
            return render_template('feedbackForm.hmtl', error=error)
    
        return render_template(
            'feedbackSuccess.html',
            rating=rating,
            comment=comment_text,
            favoriteFrog=favoriteFrog
        )
    return render_template('feedbackform.html')
    
@app.route('/admin/profiles')
def admin_profiles():
    profiles = Profile.query.all()
    return render_template('admin_profiles.html', profiles=profiles)


@app.route('/admin/feedback')
def admin_feedback():
    feedbacks = Feedback.query.all()
    return render_template('admin_feedback.html', feedbacks=feedbacks)

@app.route('/admin/profiles/deleteButton', methods=['POST'])
def admin_profilesDeleteButton():
    try:
        profileId = request.form.get('profileId', '')

        if not profileId:
            error = f"No profile id included for deletion."
            profiles = Profile.query.all()
            return render_template('admin_profiles.html', profiles=profiles, error=error)

        profile_to_delete = Profile.query.filter_by(id=profileId).first()

        if not profile_to_delete:
            error = f"No profile found with id = {profileId}"
            profiles = Profile.query.all()
            return render_template('admin_profiles.html', profiles=profiles, error=error)

        db.session.delete(profile_to_delete)

        db.session.commit()

        return redirect(url_for('admin_profiles'))

    except Exception as e:
        db.session.rollback()
        error = f"Error writing to database file."
        profiles = Profile.query.all()
        return render_template('admin_profiles.html', profiles=profiles, error=error)

@app.route('/admin/profiles/edit', methods=['GET', 'POST'])
def admin_profiles_edit():
    if request.method == 'POST':
        profileId = request.form.get('profileId', '')

        if not profileId:
            error = f"No profile id provided."
            profiles = Profile.query.all()
            return render_template('admin_profiles.html', profiles=profiles, error=error)

        profileToUpdate = Profile.query.filter_by(id=profileId).first()

        if not profileToUpdate:
            error = f"No profile found to edit with id = {profileId}."
            profiles = Profile.query.all()
            return render_template('admin_profiles.html', profiles=profiles, error=error)

        try:
            profileToUpdate.name = request.form.get(
                'name', profileToUpdate.name)
            profileToUpdate.email = request.form.get(
                'email', profileToUpdate.email)
            profileToUpdate.quan = request.form.get(
                'quan', profileToUpdate.quan)
            profileToUpdate.fop = request.form.get('fop', profileToUpdate.fop)
            profileToUpdate.servitude = request.form.get(
                'servitude', False) == "yes"
            profileToUpdate.comments = request.form.get(
                'comments', profileToUpdate.comments)
            db.session.commit()
            return redirect(url_for('admin_profiles'))
        except Exception as e:
            db.session.rollback()
            error = f"Error writing to database file."
            profiles = Profile.query.all()
            return render_template('admin_profiles.html', profiles=profiles, error=error)

    profileId = request.args.get('profileId')

    if not profileId:
        error = f"No profile id provided."
        profiles = Profile.query.all()
        return render_template('admin_profiles.html', profiles=profiles, error=error)

    profileToEdit = Profile.query.filter_by(id=profileId).first()

    if not profileToEdit:
        error = f"No profile found to edit with id = {profileId}"
        profiles = Profile.query.all()
        return render_template('admin_profiles.html', profiles=profiles, error=error)

    return render_template('profileEdit.html', profile=profileToEdit)
