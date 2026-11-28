from flask import Flask, jsonify
import os

app = Flask(__name__)


@app.route("/")
def home():
    return """
    <html>
        <head>
            <title>AWS DevOps Project</title>
        </head>
        <body>
            <h1>Welcome to AWS DevOps Project</h1>
            <p>Application is running successfully!</p>
            <p>Built using Python Flask.</p>
        </body>
    </html>
    """


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy"
    }), 200


@app.route("/api/info")
def info():
    return jsonify({
        "application": "AWS DevOps Project",
        "version": "1.0.0",
        "environment": os.getenv("APP_ENV", "development")
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
