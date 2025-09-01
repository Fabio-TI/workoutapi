# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Copia os arquivos de dependência
COPY requirements.txt .

# Instala as dependências
RUN pip install --no-cache-dir -r requirements.txt

# Copia o código da aplicação
COPY . .

# Porta padrão da API
EXPOSE 8000

# Comando padrão (para desenvolvimento)
CMD ["uvicorn", "workout_api.main:app", "--host", "0.0.0.0", "--port", "8000"]