from openai import OpenAI
import os
from pathlib import Path
import shutil
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()

def generate_chatgpt_response(prompt):
    response = client.chat.completions.create(
    model=os.getenv("SUMMARY_MODEL"),
    messages=[
        {"role": "system", "content": "Tu es un auteur de livre avec un style comme Stephen King ou John Grisham. Très compétent, avec un style très maîtrisé, direct mais descriptif, avec beaucoup de vocabulaire. Tu dois corriger l'orthographe et les tournures de phrases. Tu dois re-écrire des bout de livre avec l'avant et l'après du passage à re-écrire et possiblement compléter. Tu dois respecter la continuité de l'histoire et ne pas imaginer d'autres choses si ce n'est de re-écrire avec un style propres et y ajouter quelques détails respectant le passage proposé."},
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
        """if(os.path.isdir(current_utils)):
            shutil.rmtree(current_utils)
        os.mkdir(current_utils)"""

        CONTEXT.append(current_utils + "context.txt")
        SUMARRY.append(current_utils + "sumarry.txt")


    return (BOOKS_NAME, BOOKS_PATH, CONTEXT, SUMARRY, QUESTIONS)

def promptToRewrite (context, summary, previously, tochange, next):

    prompt = f"""
>>> TÂCHE :
Réécrire uniquement le passage fourni dans le passage à changer avec le style demandé, en conservant strictement le sens et les événements du texte original.
Complète et ajoute des détails quand il est possible de faire des liens avec le passage en cours ou le passage précédent.
Rajoute des éléments descriptifs facilitant la narration, où rajoutant un effet de style. Renforce la richesse (descriptions, sensations, émotions, dialogues plus vivants).
Evite trop de répétitions sémantiques et utilise des synonymes pour les mots trop fréquents.  
Tu dois préserver la continuité de lecture avec le passage précédent et le passage suivant, en t'appuyant sur le contexte global et le résumé complet.  
Il ne faut produire que la réécriture du passage demandé, sans introduction, sans résumé, sans commentaire, et sans modification du contenu narratif.

>>> FORMAT DE SORTIE :
- Le passage réécrit dans le style de Stephen King et John Grisham, thriller d'horreur. Tu dois corriger l'orthographe et les tournures de phrases. 
- Même découpage narratif que l'original pour que l'intégration dans le texte soit fluide.  
- Connexion fluide avec le passage précédent et le passage suivant : pas de rupture de ton, de rythme ou de logique.

>>> RÈGLES DÉTAILLÉES :
1. **Fidélité au contenu** :
   - Conserver tous les événements du passage à changer, actions et dialogues du passage à changer original.  
   - Ne supprimer ni ajouter d'éléments majeurs qui n'existent pas dans le passage à changer. 
   - Possibilité de rajouter de détails descriptifs et narratifs mineurs. 
   - Respecter la chronologie et le sens exact des actions.
   - Corriger l'orthographe et écrire dans le style d'un grand auteur.

2. **Continuité narrative** :
   - Veiller à ce que la première phrase du passage à changer réécrit s'enchaîne naturellement avec la fin du passage précédent.  
   - Veiller à ce que la dernière phrase du passage à changer réécrit prépare parfaitement le début du passage suivant.  
   - Éviter toute redite des événements déjà mentionnés dans le passage précédent.
   - Ne re-écris pas le passage précédent ou le passage suivant.

3. **Respect du style demandé** :
   - Adapter vocabulaire, rythme, tonalité, choix des descriptions et dialogues au style indiqué.  
   - Maintenir la cohérence avec l'ambiance générale de l'histoire décrite dans le contexte et le résumé.  
   - Équilibrer narration et dialogues.
   - S'il y a des chapitres, les conserver et les ré-écrire en majuscule. Respecte les sauts de lignes avant et après.
   - Tu dois corriger l'orthographe et les tournures de phrases. 

4. **Clarté et fluidité** :
   - Assurer une lecture naturelle, sans lourdeur ni phrases inutilement complexes.  
   - Utiliser des transitions fluides entre les phrases et les paragraphes.
   - Regroupe entre eux les paragraphes d'une même suite logique ou narrative.
   - Préserver la dynamique d'action ou de tension du texte original.

5. **Restrictions** :
   - Ne pas insérer d'explications méta ou de notes d'auteur.  
   - Ne pas résumer ni condenser le passage : il doit être au moins aussi détaillé que l'original.  
   - Ne pas modifier les noms propres, lieux ou faits.  

6. **Expansion qualitative sans altération du sens** :
   - Tu peux enrichir le texte en ajoutant des détails sensoriels, des nuances émotionnelles, des précisions visuelles ou des dialogues légèrement étoffés, mais uniquement si cela reste cohérent avec les événements et les informations déjà présentes.
   - Ne pas modifier, supprimer ou réinterpréter les actions ou faits du passage original.
   - L'objectif est d'augmenter légèrement le volume et la profondeur du texte, en donnant plus de texture et d'immersion, sans jamais changer ce qui se produit ni inventer de nouveaux éléments narratifs.

>>> DONNÉES FOURNIES :
> Résumé de l'histoire :
{summary}

\n> Contexte de l'histoire :
{context}

\n> Passage précédent (se termine exactement avant le passage à réécrire fournit après en dernier) :
{previously}

\n> Passage suivant (commence exactement après le passage réécrit fournit après en dernier) :
{next}

\n\n> Passage à réécrire avec le style demandé, juste ce passage à changer :
{tochange}
"""
    return (prompt)

def bookToRewrite(BOOKS_PATH, CONTEXT_PATH, SUMARRY_PATH):

    Path(os.getenv("REWRITE_PATH")).mkdir(parents=True, exist_ok=True)

    for i in range(len(BOOKS_PATH)):
        context = open(CONTEXT_PATH[i], encoding='utf-8').read()
        summary = open(SUMARRY_PATH[i], encoding='utf-8').read()
        book_input = open(BOOKS_PATH[i], encoding='utf-8').read()

        #Create rewitten book
        book_output = BOOKS_PATH[i].replace(os.getenv("BOOKS_PATH"), os.getenv("REWRITE_PATH"))
        with open(book_output, "w", encoding='utf-8') as book_out:
            book_out.write("")

        book_input = book_input.split("\n")
        #previously, tochange, next
        iline = 0
        step = 10
        previously = ">>>START OF THE BOOK<<<"
        len_book = len(book_input)
        while iline < len_book:
            print(str(round(iline/len_book*100, 1)) + "% - " + str(iline) + " / " + str(len_book))
            tochange = '\n'.join(book_input[iline:min(iline+step, len_book-1)])
            next = '\n'.join(book_input[min(iline+step+1, len_book-1):min(iline+(int(step*1.5)), len_book-1)])
            if(next.count("\n")<1):
                next = ">>>END OF THE BOOK<<<"

            prompt = promptToRewrite (context, summary, previously, tochange, next)
            previously = generate_chatgpt_response(prompt)

            with open(book_output, "a", encoding='utf-8') as book_out:
                book_out.write(previously +"\n")

            if(iline == len_book-1):
                iline == iline+1
            else:
                iline = iline + min(step, len_book-1)



if __name__ == "__main__":
    
    BOOKS_NAME, BOOKS_PATH, CONTEXT_PATH, SUMARRY_PATH, QUESTIONS_PATH = load_var(False)
    bookToRewrite(BOOKS_PATH, CONTEXT_PATH, SUMARRY_PATH)
