# Setup — Mini-Challenge 2

## 1. Criar ambiente virtual

```bash
cd /Users/ritadecassia/mestrado/fork/mini-challenge-2
python3 -m venv venv
```

## 2. Ativar o venv

**macOS/Linux:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

## 3. Instalar dependências

```bash
pip install -r requirements.txt
```

## 4. Rodar na ordem

```bash
# 1. Criar o banco de dados (usa os JSONs em MC2_release/)
python 02_criar_database.py

# 2. Gerar visualizações (q1-q8 + network graphs + wrapper)
python 11_visualizacoes_profissionais.py

# 3. (Opcional) Conexão pessoa–viagem–reunião
python 12_conexao_pessoa_viagem_reuniao.py

# 4. (Opcional) Mapas geográficos
python 10_visualizacao_geografica.py
```

## 5. Abrir no navegador

```bash
open INDEX.html
# ou
open visualizacoes_finais/q2_heatmap_atividades.html
```

## Dados necessários

Os arquivos `MC2_release/TROUT.json`, `MC2_release/FILAH.json` e `MC2_release/journalist.json` devem existir (já vêm no repositório).
