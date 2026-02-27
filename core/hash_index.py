import time
import math

class Bucket:
    """Representa um bucket no índice hash."""
    def __init__(self, capacity):
        self.capacity = capacity
        self.entries = []  # Lista de dicionários: {"key": chave, "page_id": id_da_pagina}
        self.overflow_bucket = None  # Ponteiro para o próximo bucket (Estratégia de Encadeamento)

    def is_full(self):
        return len(self.entries) >= self.capacity

    def insert(self, key, page_id):
        """Tenta inserir no bucket atual. Se estiver cheio, manda pro overflow."""
        if not self.is_full():
            self.entries.append({"key": key, "page_id": page_id})
            return True, False  # (Inserido com sucesso, Não houve overflow)
        
        # Se chegou aqui, o bucket está cheio (Overflow!)
        if self.overflow_bucket is None:
            self.overflow_bucket = Bucket(self.capacity)
            
        # Tenta inserir no bucket de overflow (recursivamente)
        _, is_new_overflow = self.overflow_bucket.insert(key, page_id)
        
        # Retorna que foi inserido, mas gerou colisão/overflow
        # Se o overflow_bucket acabou de ser criado, reportamos como um novo overflow
        return True, (self.overflow_bucket.is_full() == False and len(self.overflow_bucket.entries) == 1)

    def to_dict(self):
        """Serializa o bucket para enviar ao frontend."""
        return {
            "entries": self.entries,
            "overflow": self.overflow_bucket.to_dict() if self.overflow_bucket else None
        }

class HashIndex:
    """Gerencia a criação e operação do Índice Hash Estático."""
    def __init__(self, total_records, bucket_capacity):
        self.FR = int(bucket_capacity)
        self.NR = total_records
        
        # RN08: NB > NR / FR
        # Usamos math.ceil para garantir o arredondamento para cima e somamos uma margem 
        # para garantir que seja estritamente MAIOR (>), reduzindo um pouco as colisões iniciais.
        min_nb = math.ceil(self.NR / self.FR)
        self.NB = min_nb + int(min_nb * 0.1) # Adicionamos 10% a mais de buckets por segurança
        
        self.buckets = [Bucket(self.FR) for _ in range(self.NB)]
        
        self.build_time_ms = 0
        self.total_collisions = 0
        self.total_overflows = 0

    def hash_function(self, key):
        """
        Função Hash Determinística (RNF05). 
        Usa o algoritmo DJB2 (muito comum para strings) para gerar um número,
        e depois aplica o módulo (Resto da divisão) pelo número de buckets (NB).
        """
        hash_value = 5381
        for char in key:
            # hash_value * 33 + valor ASCII do caractere
            hash_value = ((hash_value << 5) + hash_value) + ord(char)
        
        return hash_value % self.NB

    def build_index(self, pages):
        """Constrói o índice percorrendo todas as páginas e registros (HU06)."""
        start_time = time.time()
        
        for page in pages:
            for word in page.records:
                bucket_index = self.hash_function(word)
                target_bucket = self.buckets[bucket_index]
                
                # RN14: Só contabiliza colisões quando o bucket ultrapassa o tamanho (FR).
                # Se o bucket já está cheio antes de inserirmos, é uma colisão.
                if target_bucket.is_full():
                    self.total_collisions += 1
                
                # Insere o registro. Se gerar um NOVO bucket de overflow, contabiliza.
                _, new_overflow_created = target_bucket.insert(word, page.page_id)
                if new_overflow_created:
                    self.total_overflows += 1
                    
        end_time = time.time()
        self.build_time_ms = (end_time - start_time) * 1000

    def get_statistics(self):
        """Calcula as taxas solicitadas nas HUs 12 e 13."""
        # Taxa de Colisão: % de registros que sofreram colisão (não couberam no bucket principal)
        collision_rate = (self.total_collisions / self.NR) * 100 if self.NR > 0 else 0
        
        # Taxa de Overflow: % de buckets originais que precisaram criar um bucket de overflow
        overflow_rate = (self.total_overflows / self.NB) * 100 if self.NB > 0 else 0
        
        return {
            "NB": self.NB,
            "FR": self.FR,
            "build_time_ms": round(self.build_time_ms, 2),
            "total_collisions": self.total_collisions,
            "collision_rate_percent": round(collision_rate, 2),
            "total_overflows": self.total_overflows,
            "overflow_rate_percent": round(overflow_rate, 2)
        }