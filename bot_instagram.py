from instagrapi import Client
import os
import openai
import time
import random

# ---------- CONFIGURAÇÕES ----------
IG_USERNAME = os.getenv("IG_USERNAME")
IG_PASSWORD = os.getenv("IG_PASSWORD")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
openai.api_key = OPENAI_API_KEY

# Intervalo mínimo e máximo entre ações (para parecer humano)
MIN_DELAY = 20  # segundos
MAX_DELAY = 60  # segundos

# ---------- LOGIN NO INSTAGRAM ----------
cl = Client()
cl.login(IG_USERNAME, IG_PASSWORD)

# ---------- FUNÇÃO PARA GERAR RESPOSTAS HUMANAS ----------
def gerar_resposta_humana(mensagem):
    prompt = f"""
    Você é um usuário normal do Instagram. Responda de forma curta, informal, usando emojis e gírias, 
    como se fosse humano de verdade. Não diga que é IA.
    Pergunta recebida: "{mensagem}"
    """
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=50
    )
    return response['choices'][0]['message']['content']

# ---------- LOOP PRINCIPAL ----------
while True:
    try:
        # Responder mensagens no Direct
        inbox = cl.direct_messages()
        for msg in inbox:
            if not msg.read:
                resposta = gerar_resposta_humana(msg.text)
                cl.direct_send(resposta, msg.user_id)

        # Curtir posts recentes do feed
        feed = cl.feed_timeline()
        for item in feed[:5]:  # curte os 5 primeiros posts
            if not item.user_has_liked:
                cl.media_like(item.pk)
                time.sleep(random.randint(MIN_DELAY, MAX_DELAY))

        # Responder comentários nos posts próprios
        me = cl.user_id
        medias = cl.user_medias(me, 5)  # últimos 5 posts
        for media in medias:
            comments = cl.media_comments(media.pk)
            for comment in comments:
                if comment.user.pk != me:
                    resposta = gerar_resposta_humana(comment.text)
                    cl.media_comment(media.pk, resposta)
                    time.sleep(random.randint(MIN_DELAY, MAX_DELAY))

        # Espera antes de repetir o loop
        time.sleep(random.randint(60, 120))

    except Exception as e:
        print("Erro:", e)
        time.sleep(60)
