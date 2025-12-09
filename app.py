import sqlite3
from flask import Flask, request, render_template, redirect, url_for

app = Flask(__name__)
DB_NAME = "phonebook.db"

# DB 초기화
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS friends (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            number TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# DB에서 모든 친구 가져오기
def get_all_friends():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, name, number FROM friends")
    friends = c.fetchall()
    conn.close()
    return friends

# DB에 친구 추가
def add_friend_to_db(name, number):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO friends (name, number) VALUES (?, ?)", (name, number))
    conn.commit()
    conn.close()

# DB에서 친구 삭제
def delete_friend_from_db(friend_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM friends WHERE id=?", (friend_id,))
    conn.commit()
    conn.close()

@app.route("/", methods=["GET"])
def index():
    friends = get_all_friends()
    return render_template("index.html", friends=friends)

@app.route("/add", methods=["POST"])
def add_friend():
    name = request.form.get("name")
    number = request.form.get("number")
    if name and number:
        add_friend_to_db(name, number)
    return redirect(url_for('index'))

@app.route("/delete/<int:friend_id>")
def delete_friend(friend_id):
    delete_friend_from_db(friend_id)
    return redirect(url_for('index'))


# DB에서 특정 친구 가져오기
def get_friend_by_id(friend_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, name, number FROM friends WHERE id=?", (friend_id,))
    friend = c.fetchone()
    conn.close()
    return friend


# DB에서 친구 정보 업데이트
def update_friend_in_db(friend_id, name, number):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE friends SET name=?, number=? WHERE id=?", (name, number, friend_id))
    conn.commit()
    conn.close()


@app.route('/edit/<int:friend_id>', methods=['GET'])
def edit_friend_form(friend_id):
    friend = get_friend_by_id(friend_id)
    if not friend:
        return redirect(url_for('index'))
    fid, name, number = friend
    return render_template('edit.html', friend={"id": fid, "name": name, "number": number})


@app.route('/edit/<int:friend_id>', methods=['POST'])
def edit_friend(friend_id):
    name = request.form.get('name')
    number = request.form.get('number')
    if name and number:
        update_friend_in_db(friend_id, name, number)
    return redirect(url_for('index'))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
