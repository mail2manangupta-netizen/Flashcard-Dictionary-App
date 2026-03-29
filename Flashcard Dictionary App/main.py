from flask import Flask, render_template, request, url_for
import requests
from werkzeug.utils import redirect

app = Flask(__name__)

show_answer = False
word_cache = []
weak_words = []
current_word = None

def fill_cache(n=10):
    global word_cache

    while len(word_cache) < n:
        data = get_word_data()
        word_cache.append(data)

def get_word_data():
    while True:
        word = requests.get(
            "https://random-word-api.herokuapp.com/word"
        ).json()[0]

        url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
        res = requests.get(url)

        if res.status_code == 200:
            data = res.json()
            meaning = data[0]["meanings"][0]["definitions"][0]["definition"]

            return {
                "word": word,
                "meaning": meaning
            }

@app.route('/', methods=["GET", "POST"])
def home():
    global word_cache, current_word, show_answer, weak_words

    if request.method == "POST":
        word_count = int(request.form.get("num_words"))

        word_cache = []
        weak_words = []
        current_word = None
        show_answer = False

        fill_cache(n=word_count)

        return redirect(url_for('words'))

    return render_template('index.html')

@app.route("/words", methods=["GET", "POST"])
def words():
    global show_answer, current_word

    if request.method == "POST":
        action = request.form.get("action")

        if action == "didnt":
            weak_words.append(current_word)
            show_answer = True

        elif action in ["knew", "next"]:
            try:
                current_word = word_cache.pop(0)
            except IndexError:
                return redirect(url_for('learn'))
            show_answer = False

    if current_word is None:
        try:
            current_word = word_cache.pop(0)
        except IndexError:
            return redirect(url_for('learn'))
    return render_template(
        "words.html",
        word=current_word["word"],
        meaning=current_word["meaning"],
        show_answer=show_answer
    )

@app.route('/learn')
def learn():
    return render_template('learn.html', weak_words=weak_words)


if __name__ == '__main__':
    app.run(debug=True)


