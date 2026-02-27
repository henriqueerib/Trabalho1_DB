import math
import os

class Page:
    """Representa uma página de dados na memória."""
    def __init__(self, page_id):
        self.page_id = page_id
        self.records = []  # Lista que guardará as palavras (nossas tuplas)

    def add_record(self, record):
        self.records.append(record)

    def is_full(self, max_size):
        return len(self.records) >= max_size

    def to_dict(self):
        """Facilita o envio dos dados para o Frontend (JSON)."""
        return {
            "page_id": self.page_id,
            "records": self.records
        }

class DataLoader:
    """Gerencia a leitura do arquivo e a divisão em páginas."""
    def __init__(self):
        self.pages = []
        self.total_records = 0
        self.page_size = 0

    def load_data(self, file_path, page_size):
        """Lê o TXT e divide as palavras em páginas de acordo com o page_size."""
        self.pages = []
        self.page_size = int(page_size)
        self.total_records = 0
        
        if self.page_size <= 0:
            return {"success": False, "error": "O tamanho da página deve ser maior que zero."}

        try:
            # Lendo o arquivo linha por linha para não sobrecarregar a memória de uma vez
            with open(file_path, 'r', encoding='utf-8') as file:
                current_page = Page(page_id=0)
                
                for line in file:
                    word = line.strip() # Remove espaços e quebras de linha
                    if not word:
                        continue # Ignora linhas vazias, se houver
                        
                    # Se a página atual encheu, guardamos ela e criamos uma nova
                    if current_page.is_full(self.page_size):
                        self.pages.append(current_page)
                        current_page = Page(page_id=len(self.pages))
                        
                    current_page.add_record(word)
                    self.total_records += 1
                    
                # Não podemos esquecer de adicionar a última página, mesmo que não esteja cheia
                if len(current_page.records) > 0:
                    self.pages.append(current_page)
                    
            # Retornando o resumo exigido pelos Critérios de Aceitação (CA02, CA06, CA07)
            return {
                "success": True,
                "total_records": self.total_records,
                "total_pages": len(self.pages),
                "first_page": self.pages[0].to_dict() if self.pages else None,
                "last_page": self.pages[-1].to_dict() if self.pages else None
            }

        except FileNotFoundError:
            return {"success": False, "error": f"Arquivo não encontrado no caminho: {file_path}"}
        except Exception as e:
            return {"success": False, "error": f"Erro inesperado: {str(e)}"}
            
    def get_page(self, page_id):
        """Método auxiliar para pegar uma página específica no futuro."""
        if 0 <= page_id < len(self.pages):
            return self.pages[page_id]
        return None