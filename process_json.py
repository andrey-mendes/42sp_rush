import json
import chromadb

# Importa o json do modelo inicial
def lerJSON ():
  listFilmes = []
  listTitulos = []

  # Abre o arquivo e carrega as linhas
  with open('movies.json') as f:
    filmes = json.load(f)

  # Para cada filme, cria duas listas com metadados e frases de resumos
  for item in filmes:
    for i in range (12):
      listTitulos.append({"titulo": item["titulo"]})

    
    elencoStr = item["elenco"].replace('[', '')
    elencoStr = elencoStr.replace(']', '')
    
    listFilmes.append(f"""O {item["titulo"]} é um(a) {item["tipo"]} dos gêneros {item["generos"]}, produzido(a) em {item["pais_origem"]} e apresentado(a) em {item["idioma"]}.""")  
    listFilmes.append(f"""A sinopse de {item["titulo"]} detalha que {item["sinopse"]}.""")
    listFilmes.append(f"""Os atores e atrizes {elencoStr} participaram de {item["titulo"]}.""")
    listFilmes.append(f"""Lançado(a) em {item["ano_inicio"]}, {item["titulo"]} consiste em {item["episodios"]} episódios, cada um com {item["duracao"]} minutos, e seu {item["ano_fim"]} ainda não foi especificado ou foi finalizado.""")
    listFilmes.append(f"""Com uma avaliação de {item["avaliacao"]} baseada em {item["numVotos"]} votos, {item["titulo"]} ocupa o {item["rank"]} em popularidade.""")
    listFilmes.append(f"""Os atores/atrizes de {item["titulo"]} compõem o elenco: {elencoStr}.""")
    listFilmes.append(f"""{item["titulo"]} possui uma classificação etária de {item["certificado"]} anos, explorando uma trama que combina {item["generos"]}.""")
    listFilmes.append(f"""O enredo de {item["titulo"]} acompanha a jornada de seu protagonista, conforme {item["sinopse"]}, que se estabelece em Los Angeles.""")
    listFilmes.append(f"""Para mais informações, {item["titulo"]} pode ser identificada(o) no IMDb pelo código {item["imdb_id"]}.""")
    listFilmes.append(f"""Uma representação visual de {item["titulo"]} pode ser acessada através da URL da imagem: {item["url_imagem"]}.""")
    listFilmes.append(f"""Com sua intrigante premissa e um elenco talentoso, a {item["tipo"]} {item["titulo"]} é um destaque do {item["pais_origem"]} que cativa o público em seu universo de {item["generos"]}.""")
    listFilmes.append(f"""O filme {item["titulo"]} foi estrelado pelo elenco: {elencoStr}.""")


  return listFilmes, listTitulos

# Insere no banco de dados em batches (máximo de 5000)
def inserir_em_batches(collection, documentos, metadados, ids, batch_size=5000):
  total = len(documentos)
  for i in range(0, total, batch_size):
    end = i + batch_size
    print(f"Inserindo registros {i} até {min(end, total)}...")
    collection.upsert(
      documents=documentos[i:end],
      metadatas=metadados[i:end],
      ids=ids[i:end]
    )

# Realiza a leitura do JSON e cria/busca o banco de dados
def pipelineBanco():
  filmes, titulos = lerJSON()

  # Cria o cliente
  chroma_client = chromadb.PersistentClient()
  # Cria a collection
  collection = chroma_client.get_or_create_collection(
    name="movies", 
    configuration={
      "hnsw": {
        "space": "cosine"
      }
    }
  )
  
  if (collection.count() == 0):
    inserir_em_batches(collection, filmes, titulos, [f"{i}" for i in range(0,len(filmes))])
    # Adiciona os textos a collection (upsert evita adicionar o mesmo documento)
    # collection.upsert(
    #   ids = [f"{i}" for i in range(0,len(filmes))],
    #   documents = filmes,
    #   metadatas = titulos
    # )

  return collection

# Realiza a query e retorna os N resultados mais similares
def buscaContexto(collection, query, qtd_resultados):
  results = collection.query(
    query_texts=[query],
    n_results = qtd_resultados
  )
  return results

  # Converte para lista
  # contexto = results['documents'][0]
  # distancias = results['distances'][0]
  # metadatas = results['metadatas'][0]

  # print("--- Linhas relevantes recuperadas: ----")
  # # Converte para lista e apresenta mensagem no prompt (loop maior para menor)
  # for i in range(len(contexto)):
  #   print(f"{contexto[i]} ({distancias[i]}) (meta: {metadatas[i]['titulo']})")
    
  # print("----------------------------------------")