# Step 1: Pehle batate hain ke humein Python 3.10 ka mahool chahiye
FROM python:3.10-slim

# Step 2: Container ke andar aik folder banate hain jahan hamara code rahega
WORKDIR /app

# Step 3: Pehle requirements file copy karte hain taake libraries install ho saken
COPY requirements.txt .

# Step 4: Saari zaroori Python libraries install karte hain
RUN pip install --no-cache-dir -r requirements.txt

# Step 5: Ab hum apna baqi saara code (main.py aur app folder) container me copy kar rahe hain
COPY . .

# Step 6: 'static' folder auto generate ho jaye ga jab app chale gi, lekin hum create b kar lete hain
RUN mkdir -p static

# Step 7: Ye port open karna zaroori hy taake hum API ko bahar se access kar saken
EXPOSE 8000

# Step 8: Final command jo app ko uvicorn ke zariye on kare gi
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]