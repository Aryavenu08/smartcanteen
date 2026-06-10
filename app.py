from flask import Flask, render_template, redirect, url_for, request, session
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = 'secretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///canteen.db'
db = SQLAlchemy(app)

# ---------------- Models ----------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False)

class MenuItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    available = db.Column(db.Boolean, default=True)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    item_id = db.Column(db.Integer, db.ForeignKey('menu_item.id'))
    status = db.Column(db.String(50), default='Pending')

class Ingredient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Float, nullable=False)

# --------------- Routes -----------------
@app.route('/')
def homepage():
    return render_template('index.html')

@app.route('/student/dashboard')
def student_dashboard():
    menu = MenuItem.query.filter_by(available=True).all()
    return render_template('student_dashboard.html', menu=menu)

@app.route('/order', methods=['POST'])
def place_order():
    item_id = request.form['item_id']
    student_id = session.get('user_id')
    order = Order(student_id=student_id, item_id=item_id)
    db.session.add(order)
    db.session.commit()
    return redirect(url_for('student_dashboard'))

@app.route('/chef/dashboard')
def chef_dashboard():
    orders = Order.query.all()
    return render_template('chef_dashboard.html', orders=orders)

@app.route('/admin/stock')
def admin_stock():
    ingredients = Ingredient.query.all()
    return render_template('admin_stock.html', ingredients=ingredients)

@app.route('/supplier/view')
def supplier_view():
    low_stock = Ingredient.query.filter(Ingredient.quantity < 10).all()
    return render_template('supplier_dashboard.html', ingredients=low_stock)

# ------------- Main Entry Point ----------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
