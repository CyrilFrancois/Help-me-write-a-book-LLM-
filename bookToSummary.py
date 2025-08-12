from openai import OpenAI
import os
from dotenv import load_dotenv
import shutil

load_dotenv()
client = OpenAI()

def generate_chatgpt_response(prompt):
    response = client.chat.completions.create(
    model=os.getenv("SUMMARY_MODEL"),
    messages=[
        {"role": "system", "content": "Tu es un résumeur de livre et tu dois répondre aux questions de contexte, ensuite sauter une ligne et rajouter un '@' avant de finir en faisant le résumé hexaustif du livre."},
        {"role": "user", "content": prompt}
    ],
    )
    return response.choices[0].message.content

def exiterr (err:str):
    print("ERR: " + err)
    input()
    os._exit()

def load_var(allboks=False):
    BOOKS_NAME = []
    BOOKS_PATH = []
    CONTEXT = []
    SUMARRY = []
    QUESTIONS = os.getenv("UTILS_PATH") + os.getenv("QUESTIONS") 

    book_list_all = []
    for book in os.listdir(os.getenv("BOOKS_PATH")):
            # check only text files
            if book.endswith('.txt'):
                book_list_all.append(book)
    if(len(book_list_all)==0):
        exiterr("No book found.")

    if(allboks or len(book_list_all)==1):
        BOOKS_NAME = book_list_all

    else:
        while (BOOKS_NAME == []):
            print("Which book or all? [Number or 'All']")
            for i in range(len(book_list_all)):
                print(str(i+1) + " - " + book_list_all[i])
            print ("All")
            res = input("\n>>> ")
            print(res)
            if (res.upper() == "ALL"):
                BOOKS_NAME = book_list_all
            elif (not res.isdigit()):
                print("No proper book number. (" + res + ")")
            elif (int(res)-1<0 or int(res)-1>len(book_list_all)-1):
                print("No proper book number. (" + res + ")")
            else:
                BOOKS_NAME=[book_list_all[int(res)-1]]

    for book in BOOKS_NAME:
        BOOKS_PATH.append(os.getenv("BOOKS_PATH") + book)

        current_utils = (os.getenv("UTILS_PATH") + "utils_" + book + "/")
        if(os.path.isdir(current_utils)):
            shutil.rmtree(current_utils)
        os.mkdir(current_utils)

        CONTEXT.append(current_utils + "context.txt")
        SUMARRY.append(current_utils + "sumarry.txt")


    return (BOOKS_NAME, BOOKS_PATH, CONTEXT, SUMARRY, QUESTIONS)


def writePromptToSummarize(BOOKS_PATH, CONTEXT_PATH, SUMARRY_PATH, QUESTIONS_PATH): 
    questions = open(QUESTIONS_PATH, encoding='utf-8').read()

    for i in range(len(BOOKS_PATH)):
        book = open(BOOKS_PATH[i], encoding='utf-8').read()

        prompt = f"""
>>> TÂCHE :
Tu dois créer un document en deux parties distinctes à partir du texte fourni :
1. **Réponses détaillées aux questions de contexte** : répondre rigoureusement à chaque question donnée, dans l'ordre exact et en conservant la structure et la numérotation.
2. **Résumé narratif exhaustif** : raconter l'histoire entière, dans l'ordre chronologique ou narratif le plus cohérent, de façon à ce qu'une IA puisse ensuite réécrire le livre partie par partie.

>>> FORMAT DE SORTIE :
- Partie 1 : réponses aux questions, sans omission, en respectant la structure et l'ordre des questions.
- Séparateur : un seul et unique signe `@`, précédé et suivi d'un saut de ligne.
- Partie 2 : résumé complet, détaillé et holistique de toute l'histoire.

>>> RÈGLES DÉTAILLÉES :
1. **Couverture intégrale** :
   - Inclure **tous** les personnages, principaux comme secondaires.
   - Mentionner **tous** les événements majeurs et mineurs ayant une influence sur l'intrigue.
   - Inclure toutes les relations, lieux, objets symboliques ou récurrents.
   - Ne pas oublier les sous-intrigues, même si elles ne sont pas directement liées à l'intrigue principale.
   - Respecter la chronologie interne de l'histoire ou indiquer clairement les décalages temporels (flashbacks, ellipses…).

2. **Fidélité au texte** :
   - Ne rien inventer ou modifier.
   - Ne pas interpréter ou analyser : uniquement relater les faits présents dans l'histoire.
   - Utiliser les noms exacts des personnages, lieux et objets tels qu'ils apparaissent.

3. **Clarté et précision** :
   - Rédiger des phrases complètes, claires et bien structurées.
   - Éviter les formulations vagues : préciser qui fait quoi, où, quand et pourquoi.
   - Séparer clairement chaque réponse dans la partie 1.
   - Dans la partie 2, présenter le résumé comme un récit fluide, sans liste à puces.

4. **Exhaustivité du résumé** :
   - Décrire chaque arc narratif du début à la fin.
   - Mentionner l'évolution de chaque personnage au fil de l'histoire.
   - Inclure les moments clés d'émotion, de tension ou de révélation.
   - Raconter les événements dans un ordre logique permettant de comprendre l'ensemble.

5. **Présentation stricte** :
   - Ne pas ajouter d'introduction ni de conclusion personnelle.
   - Ne pas reformuler les questions, uniquement y répondre.
   - Utiliser un seul et unique caractère `@` pour séparer les deux parties, sans texte ni symbole supplémentaire autour.

>>> DONNÉES FOURNIES :
> Questions de contexte :
{questions}

> Texte de l'histoire :
{book}
"""

        chatgpt_response = generate_chatgpt_response(prompt)
        chatgpt_response = chatgpt_response.split("@")

        with open(CONTEXT_PATH[i], "w", encoding='utf-8') as f_con:
            f_con.write(chatgpt_response[0])

        with open(SUMARRY_PATH[i], "w", encoding='utf-8') as f_sum:
            f_sum.write(chatgpt_response[1])


# Usage example
if __name__ == "__main__":

    BOOKS_NAME, BOOKS_PATH, CONTEXT_PATH, SUMARRY_PATH, QUESTIONS_PATH = load_var(False)
    writePromptToSummarize(BOOKS_PATH, CONTEXT_PATH, SUMARRY_PATH, QUESTIONS_PATH)