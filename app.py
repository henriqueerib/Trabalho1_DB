from flask import Flask, render_template, request, jsonify
import os
from core.data_loader import DataLoader
from core.hash_index import HashIndex
from core.search_engine import SearchEngine

app = Flask(__name__)

# Variáveis globais para manter o "estado" do banco de dados em memória
db_loader = None
db_index = None

@app.route('/')
def index():
    """Renderiza a página HTML principal (Frontend)."""
    return render_template('index.html')

@app.route('/api/load', methods=['POST'])
def load_data():
    """Endpoint para carregar o arquivo txt e dividir em páginas."""
    global db_loader
    data = request.json
    page_size = int(data.get('page_size', 0))
    file_path = "data/words.txt" # Caminho fixo conforme especificação
    
    db_loader = DataLoader()
    result = db_loader.load_data(file_path, page_size)
    
    return jsonify(result)

@app.route('/api/build_index', methods=['POST'])
def build_index():
    """Endpoint para construir o Índice Hash."""
    global db_loader, db_index
    
    if not db_loader or not db_loader.pages:
        return jsonify({"success": False, "error": "Carregue os dados primeiro!"})
        
    data = request.json
    bucket_size = int(data.get('bucket_size', 0))
    
    if bucket_size <= 0:
        return jsonify({"success": False, "error": "O tamanho do bucket deve ser maior que zero."})
        
    db_index = HashIndex(db_loader.total_records, bucket_size)
    db_index.build_index(db_loader.pages)
    
    stats = db_index.get_statistics()
    stats["success"] = True
    
    return jsonify(stats)

@app.route('/api/search', methods=['POST'])
def search():
    """Endpoint para buscar uma palavra comparando Índice e Table Scan."""
    global db_loader, db_index
    
    if not db_index:
        return jsonify({"success": False, "error": "Construa o índice primeiro!"})
        
    data = request.json
    search_key = data.get('search_key', '').strip()
    
    if not search_key:
        return jsonify({"success": False, "error": "Digite uma chave de busca."})
        
    engine = SearchEngine(db_loader, db_index)
    results = engine.compare_searches(search_key)
    
    # Adicionar o sucesso e enviar de volta
    results["success"] = True
    return jsonify(results)

if __name__ == '__main__':
    # Roda o servidor na porta 5000 em modo de debug
    app.run(debug=True, port=5000)