// 1. CARGA DE DADOS
async function loadData() {
    const pageSize = document.getElementById('pageSize').value;
    
    try {
        const response = await fetch('/api/load', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ page_size: pageSize })
        });
        
        const data = await response.json();
        
        if (data.success) {
            document.getElementById('totalRecords').innerText = data.total_records.toLocaleString();
            document.getElementById('totalPages').innerText = data.total_pages.toLocaleString();
            document.getElementById('loadStats').classList.remove('hidden');
            
            renderPages(data.first_page, data.last_page);
            alert("Dados carregados com sucesso!");
        } else {
            alert("Erro: " + data.error);
        }
    } catch (error) {
        console.error("Erro ao carregar dados:", error);
    }
}

function renderPages(firstPage, lastPage) {
    const vis = document.getElementById('pagesVisualizer');
    const firstBox = document.getElementById('firstPage');
    const lastBox = document.getElementById('lastPage');
    
    // Mostra os 5 primeiros registros de cada página, conforme requisito CA07
    const renderList = (page) => {
        let items = page.records.slice(0, 5).map(r => `<li>${r}</li>`).join('');
        if (page.records.length > 5) items += `<li><em>... mais ${page.records.length - 5}</em></li>`;
        return `<h4>Página ${page.page_id}</h4><ul>${items}</ul>`;
    };

    if (firstPage) firstBox.innerHTML = renderList(firstPage);
    if (lastPage) lastBox.innerHTML = renderList(lastPage);
    
    vis.classList.remove('hidden');
}

// 2. CONSTRUÇÃO DO ÍNDICE
async function buildIndex() {
    const bucketSize = document.getElementById('bucketSize').value;
    
    try {
        const response = await fetch('/api/build_index', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ bucket_size: bucketSize })
        });
        
        const data = await response.json();
        
        if (data.success) {
            document.getElementById('numBuckets').innerText = data.NB.toLocaleString();
            document.getElementById('buildTime').innerText = data.build_time_ms;
            document.getElementById('collisions').innerText = data.total_collisions.toLocaleString();
            document.getElementById('collisionRate').innerText = data.collision_rate_percent;
            document.getElementById('overflows').innerText = data.total_overflows.toLocaleString();
            document.getElementById('overflowRate').innerText = data.overflow_rate_percent;
            
            document.getElementById('indexStats').classList.remove('hidden');
            alert("Índice construído com sucesso!");
        } else {
            alert("Erro: " + data.error);
        }
    } catch (error) {
        console.error("Erro ao construir índice:", error);
    }
}

// 3. BUSCA E COMPARAÇÃO
async function searchKey() {
    const searchKey = document.getElementById('searchKey').value;
    
    if (!searchKey) {
        alert("Por favor, digite uma palavra para buscar.");
        return;
    }
    
    try {
        const response = await fetch('/api/search', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ search_key: searchKey })
        });
        
        const data = await response.json();
        
        if (data.success) {
            const idx = data.index_result;
            const scan = data.scan_result;
            const comp = data.comparison;
            
            // Atualiza Card do Índice
            document.getElementById('idxStatus').innerText = idx.found ? "✅ Encontrada" : "❌ Não encontrada";
            document.getElementById('idxPage').innerText = idx.found ? idx.page_id : "-";
            document.getElementById('idxCost').innerText = idx.cost_pages_read;
            document.getElementById('idxTime').innerText = idx.time_ms.toFixed(4);
            
            // Atualiza Card do Scan
            document.getElementById('scanStatus').innerText = scan.found ? "✅ Encontrada" : "❌ Não encontrada";
            document.getElementById('scanPage').innerText = scan.found ? scan.page_id : "-";
            document.getElementById('scanCost').innerText = scan.cost_pages_read;
            document.getElementById('scanRecords').innerText = scan.records_scanned.toLocaleString();
            document.getElementById('scanTime').innerText = scan.time_ms.toFixed(4);
            
            // Atualiza Conclusão
            const timeDiff = Math.abs(comp.time_difference_ms).toFixed(4);
            const isFaster = comp.time_difference_ms > 0;
            
            document.getElementById('timeConclusion').innerText = 
                `O Índice Hash foi ${timeDiff} ms ${isFaster ? 'MAIS RÁPIDO' : 'MAIS LENTO'} que o Table Scan.`;
                
            const costText = document.getElementById('costConclusion');
            if (comp.cost_savings_percent > 0) {
                costText.innerText = `Economia de ${comp.cost_savings_percent.toFixed(2)}% em leituras de páginas!`;
            } else {
                costText.innerText = "";
            }
            
            document.getElementById('searchResults').classList.remove('hidden');
            document.getElementById('comparisonConclusion').classList.remove('hidden');
        } else {
            alert("Erro: " + data.error);
        }
    } catch (error) {
        console.error("Erro ao realizar busca:", error);
    }
}