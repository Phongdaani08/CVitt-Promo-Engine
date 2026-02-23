from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime
import webbrowser 
from threading import Timer 

app = Flask(__name__)

# ตั้งค่าโปรโมชั่น: วันสุดท้ายคือ 23 ก.พ. 2569
PROMO_END_DATE = "2026-02-23" 

def init_db():
    conn = sqlite3.connect('database.sqlite')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS products 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                       name TEXT NOT NULL, 
                       price REAL NOT NULL, 
                       is_promo INTEGER NOT NULL, 
                       size TEXT NOT NULL, 
                       img TEXT)''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS members 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                       phone TEXT UNIQUE, 
                       name TEXT)''')
    
    conn.commit()
    conn.close()

@app.route('/get_products')
def get_products():
    conn = sqlite3.connect('database.sqlite')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products")
    products = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(products)

@app.route('/check_member', methods=['POST'])
def check_member():
    data = request.json
    phone = data.get('phone')
    conn = sqlite3.connect('database.sqlite')
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM members WHERE phone = ?", (phone,))
    member = cursor.fetchone()
    conn.close()
    if member:
        return jsonify({'found': True, 'name': member[0]})
    return jsonify({'found': False})

@app.route('/calculate', methods=['POST'])
def calculate():
    data = request.json
    items = data.get('cart', [])
    is_member = data.get('is_member', False)
    
    # --- จุดที่เพิ่ม: เช็ควันที่ปัจจุบันเทียบกับวันหมดเขต ---
    current_date = datetime.now().strftime("%Y-%m-%d")
    is_promo_active = current_date <= PROMO_END_DATE
    
    items_promo = [i for i in items if i['is_promo'] == 1 and i['size'] == '140ml']
    qty_promo = sum(i['qty'] for i in items_promo)
    
    if qty_promo > 40:
        return jsonify({
            'error': True, 
            'message': f'❌ สินค้าโปรโมชั่นจำกัดซื้อไม่เกิน 10 ชุด (40 ขวด)\nปัจจุบันคุณเลือกไป {qty_promo} ขวด กรุณาลดจำนวนลง!'
        }), 400

    s4 = qty_promo // 4
    rem = qty_promo % 4
    s2 = rem // 2
    
    # --- แก้ไข Logic ส่วนลด: ต้องอยู่ในช่วงเวลาโปรโมชั่นเท่านั้น ---
    if is_promo_active:
        if is_member:
            discount = (s4 * 10) + (s2 * 4)
        else:
            discount = (s4 * 8) + (s2 * 3)
    else:
        discount = 0 # ถ้าเกินวันที่ 23 ก.พ. ส่วนลดจะเป็น 0 ทันที

    total_normal = sum(item['qty'] * item['price'] for item in items)
    final_price = total_normal - discount
    
    return jsonify({
        'error': False,
        'total_normal': total_normal,
        'discount': discount,
        'final_price': final_price,
        'sets_4': s4,
        'sets_2': s2
    })

@app.route('/')
def index():
    return render_template('index.html')

# --- ย้ายฟังก์ชัน register_member ขึ้นมาไว้ตรงนี้ เพื่อให้ Flask รู้จักก่อนรัน Server ---
@app.route('/register_member', methods=['POST'])
def register_member():
    data = request.json
    phone = data.get('phone')
    name = data.get('name')
    
    try:
        conn = sqlite3.connect('database.sqlite')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO members (phone, name) VALUES (?, ?)", (phone, name))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': f'ยินดีต้อนรับคุณ {name} สมัครสมาชิกสำเร็จ!'})
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': '❌ เบอร์นี้เป็นสมาชิกอยู่แล้วครับ'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'เกิดข้อผิดพลาด: {str(e)}'})

def open_browser():
    webbrowser.open_new('http://127.0.0.1:5000/')

# --- ส่วนรันโปรแกรม ต้องอยู่ท้ายสุดเสมอ ---
if __name__ == '__main__':
    init_db()
    Timer(1.5, open_browser).start() 
    app.run(debug=True, use_reloader=False)