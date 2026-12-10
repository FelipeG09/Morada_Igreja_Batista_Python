"""Dados institucionais fixos (nao editaveis pelo painel).

Preencha contato e redes SOMENTE com informacoes reais: campos vazios nao sao exibidos.
Proposito, missao, visao, valores e ano de fundacao ainda sao TEXTO DE EXEMPLO:
confirme com a igreja antes de publicar.
"""

IGREJA = {
    "nome": "Morada Igreja Batista",
    "nome_curto": "Morada",
    "tagline": "Uma igreja batista dedicada à pregação do evangelho, ao cuidado das pessoas e ao serviço à comunidade.",
    "fundacao_ano": 2010,
    "proposito": "Existimos para anunciar o evangelho de Jesus Cristo, formar uma comunidade acolhedora de fé e servir as pessoas do bairro Palmital e de toda Marília.",
    "texto_padrao": "Somos uma igreja batista que existe para anunciar o evangelho de Jesus Cristo, formar uma comunidade acolhedora de fé e servir as pessoas ao nosso redor. Aqui você encontra cultos, estudos bíblicos e eventos abertos a todos, independentemente de onde você esteja em sua caminhada. Venha nos conhecer: será uma alegria receber você.",
    "missao": "Anunciar Jesus Cristo e fazer discípulos que amam a Deus e ao próximo.",
    "visao": "Ser uma igreja acolhedora, geracional e relevante, que transforma vidas pelo evangelho.",
    "valores": [
        {"titulo": "Palavra de Deus", "descricao": "Cremos na Bíblia como nossa única regra de fé e prática."},
        {"titulo": "Comunidade", "descricao": "Cuidamos uns dos outros como uma família, em pequenos grupos e na igreja como um todo."},
        {"titulo": "Serviço", "descricao": "Colocamos nossos dons à disposição de Deus e do próximo, dentro e fora da igreja."},
        {"titulo": "Missão", "descricao": "Vivemos e compartilhamos o evangelho com nossa cidade e além dela."},
    ],
    "endereco": {
        "logradouro": "R. Ninfa Pietraroia, 628",
        "complemento": "Palmital, Marília - SP",
        "cep": "17511-350",
        "mapa_url": "https://www.google.com/maps/search/?api=1&query=R.+Ninfa+Pietraroia%2C+628+-+Palmital%2C+Mar%C3%ADlia+-+SP%2C+17511-350",
        "mapa_embed_url": "https://maps.google.com/maps?q=R.+Ninfa+Pietraroia%2C+628+-+Palmital%2C+Mar%C3%ADlia+-+SP%2C+17511-350&output=embed",
    },
    "contato": {"telefone": "", "whatsapp_url": "", "email": ""},
    "social": {
        "instagram_url": "https://www.instagram.com/moradaigrejabatista/",
        "instagram_handle": "@moradaigrejabatista",
        "youtube_url": "https://www.youtube.com/@MoradaIgrejaBatista",
    },
}

MENU_SITE = [
    ("Início", "/"),
    ("Programação", "/cultos"),
    ("Eventos", "/eventos"),
    ("Sobre", "/sobre"),
    ("Contato", "/contato"),
]

MENU_PAINEL = [
    ("Conteúdo", [
        ("Páginas do site", "/admin/conteudo", "Banner da Início e texto de Programação, Eventos, Contato e Sobre."),
        ("Linha do tempo", "/admin/historia", "Marcos da história exibidos em Sobre."),
        ("Equipe", "/admin/equipe", "Liderança exibida na página Sobre."),
    ]),
    ("Cultos", [
        ("Cultos fixos", "/admin/cultos-fixos", "Agenda semanal recorrente da igreja."),
        ("Cultos com transmissão", "/admin/cultos", "Cultos com data e link de transmissão, exibidos na página Programação."),
    ]),
    ("Eventos", [
        ("Eventos", "/admin/eventos", "Cadastrar os eventos exibidos na página pública."),
    ]),
]

# Cabecalho de cada pagina interna (usado no site e na pre-visualizacao do painel).
CABECALHOS = {
    "cultos": {"arte": "programacao", "kicker": "Agenda semanal", "titulo": "Nossa Programação",
               "subtitulo": "Toda semana temos momentos para adorar, aprender e orar juntos. Escolha o que combina com sua rotina, ou venha em todos."},
    "eventos": {"arte": "eventos", "kicker": "Participe", "titulo": "Eventos",
                "subtitulo": "Confira a programação de eventos da igreja."},
    "contato": {"arte": "contato", "kicker": "Fale conosco", "titulo": "Contato",
                "subtitulo": "Tem alguma dúvida, pedido de oração ou quer saber mais sobre a igreja? Adoraríamos ouvir você."},
    "sobre": {"arte": "sobre", "kicker": "Quem somos", "titulo": "Sobre a Morada", "subtitulo": IGREJA["proposito"]},
}
