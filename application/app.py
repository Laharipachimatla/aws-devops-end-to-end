
from flask import Flask, jsonify
import os
import redis

app = Flask(__name__)

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=int(os.getenv("REDIS_PORT", "6379")),
    decode_responses=True,
    socket_connect_timeout=3,
    socket_timeout=3
)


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
            <p>Built using Python Flask and Redis.</p>
            <a href="/api/info">Application Info</a>
            <br>
            <a href="/api/visits">Visitor Counter</a>
        </body>
    </html>
    """


@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/api/info")
def info():
    return jsonify({
        "application": "AWS DevOps Project",
        "version": "1.1.0",
        "environment": os.getenv("APP_ENV", "development")
    })


@app.route("/api/visits")
def visits():
    try:
        count = redis_client.incr("visitors")

        return jsonify({
            "application": "AWS DevOps Project",
            "visitors": count
        })

    except redis.exceptions.RedisError:
        app.logger.exception("Redis operation failed")

        return jsonify({
            "error": "Redis service unavailable"
        }), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
