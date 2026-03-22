
from flask import Flask
import time, random

app = Flask(__name__)

@app.route("/test")
def test():
    delay = random.uniform(0.05, 0.3)
    time.sleep(delay)
    return {"message": "ok", "delay": delay}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
