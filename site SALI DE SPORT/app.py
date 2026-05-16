from flask import Flask, render_template, redirect, url_for, flash, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, current_user, login_required, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

# ============ INIȚIALIZARE ============
app = Flask(__name__)
app.config['SECRET_KEY'] = 'cheie-secreta-gym-moldova-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///gym_reviews.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ============ MODELE BAZĂ DATE ============
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    reviews = db.relationship('Review', backref='author', lazy=True)

class Gym(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    image_url = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    reviews = db.relationship('Review', backref='gym', lazy=True, cascade='all, delete-orphan')
    
    @property
    def average_rating(self):
        if not self.reviews:
            return 0
        return sum(review.rating for review in self.reviews) / len(self.reviews)
    
    @property
    def reviews_count(self):
        return len(self.reviews)

class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    gym_id = db.Column(db.Integer, db.ForeignKey('gym.id'), nullable=False)

# ============ LOGIN MANAGER ============
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Te rugăm să te autentifici pentru a lăsa o recenzie!'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ============ CREARE BAZĂ DATE ȘI DATE INITIALE ============
with app.app_context():
    db.create_all()
    
    if Gym.query.count() == 0:
        sali_moldova = [
            Gym(
                name='World Class Chișinău',
                address='Str. Albișoara 80/3, Chișinău, Moldova',
                description='''🏋️‍♂️ WORLD CLASS CHIȘINĂU - Cea mai mare rețea de fitness din Moldova

📌 APARATE ȘI DOTĂRI:
• Zonă Cardio: 15 benzi de alergare Life Fitness, 10 eliptice, 8 biciclete staționare, 5 aparate vâslit
• Zonă Forță: 20 aparate Technogym, 20 gantere (1kg-50kg), 10 bănci reglabile, 4 cadre pentru genuflexiuni
• Piscină semi-olimpică 25m cu 5 culoare
• Saună finlandeză și baie de aburi
• Sală de yoga și stretching (30 locuri)
• Sală de spinning cu 30 de biciclete
• Sală de box cu saci și ring
• Zonă de crossfit cu funii, cutii, anvelope

🎯 AMENAJĂRI:
• Aer condiționat centralizat
• Vestiare premium cu dușuri și uscătoare de păr
• Locker-e electronice gratuite
• Bar sportiv cu smoothie-uri proteice
• Parcare subterană
• WiFi gratuit

⏰ PROGRAM: Non-stop (24/7)
📞 Contact: +373 22 123 456''',
                image_url='https://images.pexels.com/photos/1954524/pexels-photo-1954524.jpeg?w=400&h=300&fit=crop'
            ),
            Gym(
                name='Fitness House Chișinău',
                address='Str. 31 August 1989, 78, Chișinău, Moldova',
                description='''💪 FITNESS HOUSE CHIȘINĂU - Sală premium în centrul capitalei

📌 APARATE ȘI DOTĂRI:
• Zonă Cardio: 12 benzi de alergare BH Fitness, 8 eliptice, 6 biciclete orizontale, 4 biciclete verticale
• Zonă Forță: 15 aparate Hammer Strength, rack-uri pentru powerlifting, gantere 1kg-60kg
• CrossFit: funie de cățărare 8m, cutii de sărituri, saci de box (6 buc), bari olimpice
• Sală de aerobic cu 25 de locuri
• Zonă de stretching și pilates
• Antrenori personali certificați
• Programe personalizate de nutriție

🎯 AMENAJĂRI:
• Aer condiționat individual
• Vestiare moderne cu coduri PIN
• Dușuri cu presiune reglabilă
• Tonete de închiriat
• Cafenea cu produse sănătoase
• Terasă de relaxare

⏰ PROGRAM: Luni-Vineri 06:00-23:00, Weekend 08:00-21:00
📞 Contact: +373 22 234 567''',
                image_url='https://images.pexels.com/photos/841130/pexels-photo-841130.jpeg?w=400&h=300&fit=crop'
            ),
            Gym(
                name="Gold's Gym Chișinău",
                address='Centrul Comercial Malldova, Bd. Ștefan cel Mare 1, Chișinău',
                description='''🏆 GOLD'S GYM CHIȘINĂU - Sală internațională cu standarde înalte

📌 APARATE ȘI DOTĂRI:
• Zonă Cardio: 20 benzi de alergare Matrix, 12 eliptice, 10 biciclete, 8 steppere
• Zonă Forță: 25 aparate selectorizate, gantere 1kg-70kg, bănci olimpice, Smith machine
• Sală de TRX și functional training
• Ring de box profesionist
• Sală de crossfit complet utilată
• Zonă de recuperare cu role și masaj
• Cabinete de kinetoterapie

🎯 AMENAJĂRI:
• Sistem audio premium
• Vestiare VIP separate
• Saună uscată și umedă
• Ciupercă de masaj
• Magazin cu nutriție sportivă
• Loc de joacă pentru copii
• Parcare supravegheată

⏰ PROGRAM: Luni-Duminică 07:00-22:00
📞 Contact: +373 22 345 678''',
                image_url='https://images.pexels.com/photos/4498362/pexels-photo-4498362.jpeg?w=400&h=300&fit=crop'
            ),
            Gym(
                name='BodyLab Fitness Chișinău',
                address='Str. Ceucari 5/1, Chișinău, Moldova',
                description='''🔥 BODYLAB FITNESS CHIȘINĂU - Sală modernă cu zone specializate

📌 APARATE ȘI DOTĂRI:
• Zonă Cardio: 10 benzi de alergare, 6 eliptice, 5 biciclete spinning, 3 aparate vâslit
• Zonă Forță: 12 aparate multifuncționale, gantere până la 50kg, bănci ajustabile
• Sală de aerobic cu oglindă panoramică
• Zonă de pilates cu echipamente reformer
• Sală de yoga încălzită
• Zonă de kickboxing

🎯 AMENAJĂRI:
• Sistem de ventilație avansat
• Vestiare moderne
• Dușuri termostatice
• Uscătoare de păr profesionale
• Bar cu smoothie bar
• Terasă panoramică

⏰ PROGRAM: Luni-Vineri 07:00-22:30, Weekend 09:00-20:00
📞 Contact: +373 22 456 789''',
                image_url='https://images.pexels.com/photos/4162488/pexels-photo-4162488.jpeg?w=400&h=300&fit=crop'
            ),
            Gym(
                name='Olymp Fitness Bălți',
                address='Str. Ștefan cel Mare 42, Bălți, Moldova',
                description='''⭐ OLYMP FITNESS BĂLȚI - Cea mai mare sală din nordul Moldovei

📌 APARATE ȘI DOTĂRI:
• Zonă Cardio: 8 benzi de alergare, 6 eliptice, 4 biciclete, 3 aparate step
• Zonă Forță: 15 aparate de forță, gantere 1kg-45kg, bănci de presă
• Sală de aerobic cu podea specială
• Teren de baschet și badminton
• Zonă de stretching
• Saună

🎯 AMENAJĂRI:
• Locker-e sigure
• Dușuri calde
• Cafenea în incintă
• Parcare gratuită
• Camere de supraveghere

⏰ PROGRAM: Luni-Vineri 08:00-22:00, Weekend 09:00-20:00
📞 Contact: +373 231 234 56''',
                image_url='https://images.pexels.com/photos/4498361/pexels-photo-4498361.jpeg?w=400&h=300&fit=crop'
            ),
            Gym(
                name='PowerGym Tiraspol',
                address='Str. 25 Octombrie 105, Tiraspol, Moldova',
                description='''💯 POWERGYM TIRASPOL - Sală de forță pentru culturism și powerlifting

📌 APARATE ȘI DOTĂRI:
• Zonă Forță: 20 rack-uri de powerlifting, bănci olimpice, Smith machine
• Haltere și discuri: discuri olimpice până la 250kg, bari de calitate profesională
• Gantere: set complet 1kg-60kg
• Aparate de forță: 15 aparate selectorizate
• Cabluri și prese multifuncționale
• Zonă de încălzire cu benzi de alergare și biciclete

🎯 AMENAJĂRI:
• Podea specială amortizantă
• Vestiare spațioase
• Dușuri cu apă caldă
• Bar cu băuturi proteice
• Atmosferă motivațională
• Muzică energizantă

⏰ PROGRAM: Luni-Duminică 09:00-21:00
📞 Contact: +373 533 123 45''',
                image_url='https://images.pexels.com/photos/4498363/pexels-photo-4498363.jpeg?w=400&h=300&fit=crop'
            )
        ]
        
        for sala in sali_moldova:
            db.session.add(sala)
        
        db.session.commit()
        print("✅ S-au adăugat 6 săli de sport din Moldova cu descrieri detaliate!")

# ============ RUTELE APLICAȚIEI ============

@app.route('/')
def index():
    gyms = Gym.query.all()
    return render_template('index.html', gyms=gyms)

@app.route('/gym/<int:gym_id>')
def gym_detail(gym_id):
    gym = Gym.query.get_or_404(gym_id)
    reviews = Review.query.filter_by(gym_id=gym_id).order_by(Review.created_at.desc()).all()
    return render_template('gym_detail.html', gym=gym, reviews=reviews)

@app.route('/gym/<int:gym_id>/review', methods=['GET', 'POST'])
@login_required
def add_review(gym_id):
    gym = Gym.query.get_or_404(gym_id)
    
    existing_review = Review.query.filter_by(user_id=current_user.id, gym_id=gym_id).first()
    if existing_review:
        flash('Ai lăsat deja o recenzie pentru această sală!', 'warning')
        return redirect(url_for('gym_detail', gym_id=gym_id))
    
    if request.method == 'POST':
        rating = request.form.get('rating')
        comment = request.form.get('comment')
        
        if rating and comment:
            review = Review(
                rating=int(rating),
                comment=comment,
                user_id=current_user.id,
                gym_id=gym_id
            )
            db.session.add(review)
            db.session.commit()
            flash('Recenzia ta a fost adăugată cu succes!', 'success')
            return redirect(url_for('gym_detail', gym_id=gym_id))
        else:
            flash('Te rugăm să completezi toate câmpurile!', 'danger')
    
    return render_template('add_review.html', gym=gym)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if not username or not email or not password:
            flash('Te rugăm să completezi toate câmpurile!', 'danger')
            return redirect(url_for('register'))
        
        if password != confirm_password:
            flash('Parolele nu coincid!', 'danger')
            return redirect(url_for('register'))
        
        if len(password) < 6:
            flash('Parola trebuie să aibă cel puțin 6 caractere!', 'danger')
            return redirect(url_for('register'))
        
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Acest email este deja înregistrat!', 'danger')
            return redirect(url_for('register'))
        
        hashed_password = generate_password_hash(password)
        user = User(
            username=username,
            email=email,
            password=hashed_password
        )
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        flash(f'Bine ai venit, {username}! Contul tău a fost creat cu succes.', 'success')
        return redirect(url_for('index'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash(f'Bine ai revenit, {user.username}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Email sau parolă incorectă!', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Ai fost delogat cu succes.', 'info')
    return redirect(url_for('index'))

@app.route('/my-reviews')
@login_required
def my_reviews():
    reviews = Review.query.filter_by(user_id=current_user.id).order_by(Review.created_at.desc()).all()
    return render_template('my_reviews.html', reviews=reviews)

# ============ PORNIRE APLICAȚIE ============
if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 GymReviews Moldova - Site de recenzii săli de sport")
    print("📱 Accesează: http://localhost:5000")
    print("👤 Înregistrează-te pentru a lăsa recenzii")
    print("⭐ Poți da rating de la 1 la 5 stele")
    print("💪 Fiecare sală are descriere detaliată cu aparate și amenajări")
    print("="*60 + "\n")
    app.run(debug=False, host='127.0.0.1', port=5000, use_reloader=False)