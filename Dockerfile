# =========================================================
# 1️⃣ Base image – lightweight Python runtime
#    (uses Debian slim for a smaller footprint)
# =========================================================
FROM python:3.12-slim AS base

# Set build‑time arguments (you can override at build time)
ARG PYTHONDONTWRITEBYTECODE=1
ARG PYTHONUNBUFFERED=1

# ---------------------------------------------------------
# 2️⃣ Create a non‑root user that will run the app
# ---------------------------------------------------------
RUN addgroup --system streamlit && \
    adduser --system --ingroup streamlit streamlit

# ---------------------------------------------------------
# 3️⃣ Install system dependencies required by many
#    Python libraries (e.g., libpq-dev for psycopg2)
#    Feel free to trim this list for your exact needs
# ---------------------------------------------------------
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# ---------------------------------------------------------
# 4️⃣ Set working directory inside container
# ---------------------------------------------------------
WORKDIR /app

# ---------------------------------------------------------
# 5️⃣ Install Python dependencies
# ---------------------------------------------------------
#   * Copy only the requirements file first so that Docker
#     can cache the pip install step when requirements
#     don't change.docker build -t 
COPY requirements.txt .

#   * Install in a dedicated venv inside the container
#     (keeps the base image clean)
RUN python -m venv venv && \
    . venv/bin/activate && \
    pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ---------------------------------------------------------
# 6️⃣ Copy the rest of the application code
# ---------------------------------------------------------
COPY . .

# ---------------------------------------------------------
# 7️⃣ Expose the default Streamlit port
# ---------------------------------------------------------
EXPOSE 8501

# ---------------------------------------------------------
# 8️⃣ Switch to the non‑root user created earlier
# ---------------------------------------------------------
USER streamlit

# ---------------------------------------------------------
# 9️⃣ Define the command to run the app
#     --server.port: match the exposed port
#     --server.address 0.0.0.0: bind to all interfaces
# ---------------------------------------------------------
CMD ["venv/bin/streamlit", "run", "./src/app.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
