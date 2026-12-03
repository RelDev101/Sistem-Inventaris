from dotenv import load_dotenv
from inventory_app import create_app

# Load local developer settings; Docker Compose passes .env directly to the container.
load_dotenv()

app = create_app()


if __name__ == "__main__":
    # Local development only. The container uses Gunicorn via the Dockerfile.
    app.run(host="127.0.0.1", port=5000, debug=False)
