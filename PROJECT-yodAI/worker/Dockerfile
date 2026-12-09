# Use a small official Python base image
FROM python:3.11-slim

# Set working directory inside the container
WORKDIR /worker

# Copy dependency file first (if you have requirements.txt)
# This way Docker can cache dependency installation
RUN apt-get update && apt-get install -y build-essential
COPY requirements.txt ./
ENV CMAKE_ARGS="-DGGML_NATIVE=OFF"
RUN pip install --no-cache-dir --force-reinstall -r requirements.txt

#installs the Qwen LLM for yoda generation
RUN python -c "from huggingface_hub import hf_hub_download as d; d('Qwen/Qwen2.5-3B-Instruct-GGUF','qwen2.5-3b-instruct-q4_k_m.gguf')"

#below line makes sure we dont check huggingface on pod startup, it sets huggingface offline and uses what we just installed above
ENV HF_HUB_OFFLINE=1

# Copy the rest of your application code
COPY . .

# Expose a port (adjust if your server binds a different one)
EXPOSE 5000

# Run the Python program
CMD ["python", "worker.py"]
