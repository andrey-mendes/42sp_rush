import process_json
import json
from pydantic import BaseModel

# IA
from config import API_KEY
from google import genai
from google.genai.types import GenerateContentConfig

baseUser = []

# Função para realizar a chamada da IA para o modelo Gemini Flash 2.5
def consultaIA(prompt, instrucao):
    # Busca a chave API no arquivo de configuração
    client = genai.Client(api_key=API_KEY)
    # Realiza a chamada enviando o modelo Gemini Flash 2.5
    response = client.models.generate_content(
        model = "gemini-2.5-flash",
        contents = prompt, 
        config = GenerateContentConfig(
          system_instruction=[instrucao]
        )
    )
    # Retorna a resposta retornada pela IA
    return response.text

# Busca o filme na base de usuário
def search_movie(movie_id: str) -> int:
  for i, filme in enumerate(baseUser):
    # print (filme['titulo'], movie_id)
    if (filme['titulo'] == movie_id):
      # print (f"i")
      return i
    
  return -1

# Adiciona o filme a base
def add_base(movie_id) -> int:
  baseUser.append({"titulo": movie_id, "nota": -1, "assistido": False, "favoritado": False})
  return len(baseUser) - 1 

# Adiciona filme aos favoritos
def add_to_favorites(movie_id: str) -> str:
  filmeIndex = search_movie(movie_id)

  if (filmeIndex == -1):
    filmeIndex = add_base(movie_id)
    
  baseUser[filmeIndex]["favoritado"] = True
  return f"{movie_id} foi adicionado aos seus favoritos"

# Retorna a nota do usuário para o filme
def get_rating(movie_id: str) -> str:
  filmeIndex = search_movie(movie_id)

  if (filmeIndex == -1):
    filmeIndex = add_base(movie_id)
    return f"{movie_id} ainda não foi avaliado"
  elif (baseUser[filmeIndex]['nota'] == "-1"):
    return f"{movie_id} ainda não foi avaliado"
  else:
    return f"{movie_id} foi avaliado com a nota {baseUser[filmeIndex]['nota']}"

# Define uma nota para o filme
def set_rating(movie_id: str, rating: int) -> str:
  filmeIndex = search_movie(movie_id)

  if (filmeIndex == -1):
    filmeIndex = add_base(movie_id)

  baseUser[filmeIndex]["nota"] = str(rating)
  return f"A nota {rating} foi registrada para o filme {movie_id}"

# Verifica se o filme foi assistido
def check_watched(movie_id: str) -> bool:
  filmeIndex = search_movie(movie_id)

  if (filmeIndex == -1):
    filmeIndex = add_base(movie_id)
    return False
  elif (baseUser[filmeIndex]['assistido'] == False):
    return False
  else:
    return True

# Marca um filme como assistido
def set_watched(movie_id: str) -> str: 
  filmeIndex = search_movie(movie_id)

  if (filmeIndex == -1):
    filmeIndex = add_base(movie_id)

  baseUser[filmeIndex]["assistido"] = True
  return f"{movie_id} foi marcado como assistido"


# MAIN
if __name__ == "__main__":
  # Realiza a criação/busca do banco 
  collection = process_json.pipelineBanco()

  # Realiza a primeira pergunta    
  question = input("Q: ")

  # Enquanto a pergunta não for bye, continua aguardando
  while(question != "bye"):
    results = process_json.buscaContexto(collection, question, 50)
    context = results['documents'][0]
    metadatas = results['metadatas'][0]

    # IA responsável por definir ações: informação ou ação
    secretaria = consultaIA(
      f"{question}", 
      "Você é um agente orquestrador responsável por interpretar uma pergunta inputada pelo usuário e categoriza-la de acordo com os seguintes parâmetros: informação ou ação. Caso o parametro seja informação retorne a saida {\"instrucao\": \"INFORMACAO\"}<instrucao>Se limite a responder apenas com o JSON, sem tags XML, comentários adicionais ou aspas</instrucao>. Caso o parâmetro seja ação, interprete e categorize o tipo de ação de acordo com as seguintes categorias: [{'nome_categoria': 'add_to_favorites', 'descricao': 'Adiciona filme aos favoritos'},{'nome_categoria': 'get_rating', 'descricao': 'Retorna a nota do usuário para o filme'},{'nome_categoria': 'set_rating', 'descricao': 'Define uma nota para o filme'},{'nome_categoria': 'check_watched', 'descricao': 'Verifica se o filme foi assistido'},{'nome_categoria': 'set_watched', 'descricao': 'Marca um filme como assistido'}] <exemplo><entrada>Gostaria de dar a nota a cinco para o filme X</entrada><saida>{'instrucao': X, 'titulo': X, 'nota': X}</saida></exemplo><instrucao>Se limite a responder apenas com o JSON, sem tags XML, comentários adicionais ou aspas</instrucao>",
    )
    
    secretaria = secretaria.replace("```json", "")
    secretaria = secretaria.replace("```", "")

    # Converte a string retornada pelo modelo para JSON
    # print(secretaria)
    secretaria = json.loads(secretaria)
    # print(secretaria)

    # print(f"De acordo com o contexto {context} responda a seguinte pergunta: {question}")

    if (secretaria["instrucao"] == "add_to_favorites"):
      answer = add_to_favorites(secretaria['titulo'])
    elif (secretaria["instrucao"] == "get_rating"):
      answer = get_rating(secretaria['titulo'])
    elif (secretaria["instrucao"] == "set_rating"):
      answer = set_rating(secretaria['titulo'], secretaria['nota'])
    elif (secretaria["instrucao"] == "check_watched"):
      answer = check_watched(secretaria['titulo'])
      if (answer == True):
        answer = f"{secretaria['titulo']} foi assistido"
      else:
        answer = f"{secretaria['titulo']} não foi assistido"
    elif (secretaria["instrucao"] == "set_watched"):
      set_watched(secretaria['titulo'])
    else:
      # Apresenta resposta pra questão
      answer = consultaIA(
        f"De acordo com o contexto {context} responda a seguinte pergunta: {question}", 
        f"Você é um chatbot especialista em filmes e séries, responsável por responder perguntas e curiosidades sobre títulos de acordo com o contexto recebido."
      )

    # print(baseUser)


    print(f"A: {answer}\n")

    # Pega a próxima pergunta
    question = input("Q: ")