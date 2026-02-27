import os
from core.data_loader import DataLoader
from core.hash_index import HashIndex
from core.search_engine import SearchEngine  # Importamos o nosso novo motor de busca

def run_test():
    FILE_PATH = "data/words.txt"
    TAMANHO_PAGINA = 100
    TAMANHO_BUCKET = 50

    print("--- A INICIAR TESTE DO MOTOR DE BASE DE DADOS ---")
    
    if not os.path.exists(FILE_PATH):
        print(f"ERRO: Ficheiro não encontrado em {FILE_PATH}")
        return

    # 1 e 2. Carga de Dados e Construção do Índice
    print(f"\n1. A carregar dados de {FILE_PATH}...")
    loader = DataLoader()
    load_result = loader.load_data(FILE_PATH, TAMANHO_PAGINA)
    
    if not load_result["success"]:
        print(f"Erro na carga: {load_result['error']}")
        return
        
    print(f"\n2. A construir o Índice Hash Estático...")
    index = HashIndex(load_result['total_records'], TAMANHO_BUCKET)
    index.build_index(loader.pages)
    
    # 3. Teste de Buscas (Table Scan vs Index)
    print("\n3. A testar o Motor de Busca...")
    search_engine = SearchEngine(loader, index)
    
    # Vamos recolher a primeira e a última palavra carregadas para o nosso teste
    palavra_inicio = loader.pages[0].records[0]
    palavra_fim = loader.pages[-1].records[-1]
    palavra_inexistente = "palavra_que_nao_existe_123"
    
    palavras_para_testar = [palavra_inicio, palavra_fim, palavra_inexistente]
    
    for palavra in palavras_para_testar:
        print(f"\n{'='*50}")
        print(f"A pesquisar pela chave: '{palavra}'")
        print(f"{'='*50}")
        
        resultados = search_engine.compare_searches(palavra)
        
        idx_res = resultados["index_result"]
        scan_res = resultados["scan_result"]
        comp = resultados["comparison"]
        
        print(f"Estado: {'Encontrada' if idx_res['found'] else 'NÃO encontrada'}")
        if idx_res['found']:
            print(f"Página de dados: {idx_res['page_id']}")
            
        print(f"\n[Índice Hash]")
        print(f" - Custo (Leituras): {idx_res['cost_pages_read']}")
        print(f" - Tempo de execução: {idx_res['time_ms']:.4f} ms")
        
        print(f"\n[Table Scan]")
        print(f" - Custo (Leituras): {scan_res['cost_pages_read']}")
        print(f" - Registos lidos: {scan_res.get('records_scanned', 0)}")
        print(f" - Tempo de execução: {scan_res['time_ms']:.4f} ms")
        
        print(f"\n[CONCLUSÃO]")
        estado_rapidez = "mais rápido" if comp['time_difference_ms'] > 0 else "mais lento"
        print(f" -> O Índice foi {abs(comp['time_difference_ms']):.4f} ms {estado_rapidez}.")
        if comp['cost_savings_percent'] > 0:
            print(f" -> Poupança de {comp['cost_savings_percent']:.2f}% em leituras no disco/memória!")

if __name__ == "__main__":
    run_test()