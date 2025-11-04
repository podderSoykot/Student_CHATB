# Use the official Python image as a base image
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Set work directory
WORKDIR /app

# Copy project files
COPY . /app/

# Install dependencies
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir fastapi uvicorn psycopg2-binary python-dotenv

# Expose the API port
EXPOSE 8000

# Start the FastAPI app with uvicorn
CMD ["uvicorn", "chatbot_bot.chatbot:app", "--host", "0.0.0.0", "--port", "8000"]
