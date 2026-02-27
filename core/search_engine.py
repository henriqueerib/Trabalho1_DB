import time

class SearchEngine:
    """Motor de busca que executa e compara Table Scan vs Index Search."""
    
    def __init__(self, data_loader, hash_index):
        self.data_loader = data_loader
        self.hash_index = hash_index

    def search_by_index(self, search_key):
        """Busca usando o Índice Hash Estático (HU09)."""
        # Usamos perf_counter porque a busca em RAM será em microssegundos
        start_time = time.perf_counter() 
        
        # 1. Aplica a função hash na chave para achar o bucket
        bucket_idx = self.hash_index.hash_function(search_key)
        current_bucket = self.hash_index.buckets[bucket_idx]
        
        cost_pages_read = 0
        found = False
        target_page_id = None
        
        # 2. Procura no bucket e nos seus overflows
        while current_bucket is not None and not found:
            cost_pages_read += 1 # Custo de ler 1 bloco de índice (bucket)
            
            for entry in current_bucket.entries:
                if entry["key"] == search_key:
                    target_page_id = entry["page_id"]
                    found = True
                    break
            
            if not found:
                current_bucket = current_bucket.overflow_bucket
                
        # 3. Recupera a página de dados
        if found:
            cost_pages_read += 1 # Custo de carregar a página de dados
            # A tupla já foi localizada virtualmente pela chave
            
        end_time = time.perf_counter()
        time_ms = (end_time - start_time) * 1000

        return {
            "method": "Index Search",
            "found": found,
            "search_key": search_key,
            "page_id": target_page_id,
            "cost_pages_read": cost_pages_read, # Geralmente 2: 1 Bucket + 1 Página de Dados
            "time_ms": time_ms
        }

    def table_scan(self, search_key):
        """Busca sequencial varrendo todas as páginas (HU10)."""
        start_time = time.perf_counter()
        
        cost_pages_read = 0
        found = False
        target_page_id = None
        records_scanned = 0
        
        # 1. Varre página por página
        for page in self.data_loader.pages:
            cost_pages_read += 1 # Custo de carregar a página de dados
            
            # 2. Varre registro por registro dentro da página
            for record in page.records:
                records_scanned += 1
                if record == search_key:
                    target_page_id = page.page_id
                    found = True
                    break # Para de ler registros nesta página
            
            if found:
                break # Para de ler novas páginas
                
        end_time = time.perf_counter()
        time_ms = (end_time - start_time) * 1000

        return {
            "method": "Table Scan",
            "found": found,
            "search_key": search_key,
            "page_id": target_page_id,
            "cost_pages_read": cost_pages_read, # Pode ser até o total de páginas!
            "records_scanned": records_scanned,
            "time_ms": time_ms
        }
        
    def compare_searches(self, search_key):
        """Executa ambas as buscas e gera a comparação (HU11)."""
        index_result = self.search_by_index(search_key)
        scan_result = self.table_scan(search_key)
        
        # Diferença de tempo e custo
        time_diff = scan_result['time_ms'] - index_result['time_ms']
        
        # Proteção contra divisão por zero
        if scan_result['cost_pages_read'] > 0:
            cost_savings_percent = ((scan_result['cost_pages_read'] - index_result['cost_pages_read']) / scan_result['cost_pages_read']) * 100
        else:
            cost_savings_percent = 0
            
        return {
            "index_result": index_result,
            "scan_result": scan_result,
            "comparison": {
                "time_difference_ms": time_diff,
                "cost_savings_percent": cost_savings_percent
            }
        }