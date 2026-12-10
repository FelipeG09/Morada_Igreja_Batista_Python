"""Copia o conteudo do site anterior (Supabase) para este banco.

    python manage.py importar_supabase --env CAMINHO/.env.local [--com-imagens]

Usa apenas a chave publica (anon). Pode ser rodado mais de uma vez, mas
sobrescreve o que tiver sido editado aqui nos mesmos registros.
"""
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit
from urllib.request import Request, urlopen

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.utils.dateparse import parse_date, parse_datetime

from igreja.imagens import preparar_imagem
from igreja.models import Culto, Evento, MarcoHistoria, MembroEquipe, Pagina, ServicoFixo

TABELAS = {
    "cultos": (Culto, ["titulo", "data_hora", "link_youtube"], None),
    "servicos_fixos": (ServicoFixo, ["nome", "dia_semana", "horario", "duracao_minutos", "descricao", "destaques", "ordem"], None),
    "eventos": (Evento, ["titulo", "descricao", "data", "horario", "cep", "numero", "local", "valores"], ("imagem_capa", "imagem_capa_url")),
    "equipe": (MembroEquipe, ["nome", "cargo", "bio", "ordem"], ("foto", "foto_url")),
    "historia_marcos": (MarcoHistoria, ["ano", "titulo", "descricao", "ordem"], None),
}
PODEM_SER_NULOS = {"data", "duracao_minutos"}
# So a Inicio tem banner; outras linhas do banco antigo sao sobras.
PAGINAS = {"inicio", "cultos", "eventos", "contato", "sobre"}


class Command(BaseCommand):
    help = "Importa o conteúdo do site anterior."

    def add_arguments(self, parser):
        parser.add_argument("--env", required=True, help="arquivo .env.local do site anterior")
        parser.add_argument("--com-imagens", action="store_true", help="também baixa as imagens")

    def handle(self, *args, env, com_imagens, **opcoes):
        valores = dict(
            linha.split("=", 1)
            for linha in Path(env).read_text(encoding="utf-8").splitlines()
            if "=" in linha and not linha.startswith("#")
        )
        self.url = valores.get("NEXT_PUBLIC_SUPABASE_URL", "").strip().rstrip("/")
        self.chave = valores.get("NEXT_PUBLIC_SUPABASE_ANON_KEY", "").strip()
        if not self.url.startswith("https://") or not self.chave:
            raise CommandError("Não achei a URL e a chave pública no arquivo informado.")
        self.com_imagens = com_imagens
        self.imagens = self.pendentes = 0

        for tabela, (modelo, campos, imagem) in TABELAS.items():
            linhas = self._ler(tabela)
            for linha in linhas:
                dados = {}
                for campo in campos:
                    valor = linha.get(campo)
                    if campo == "data_hora":
                        valor = parse_datetime(valor)
                    elif campo == "data":
                        valor = parse_date(valor) if valor else None
                    elif valor is None and campo not in PODEM_SER_NULOS:
                        valor = [] if campo == "destaques" else (0 if campo == "ordem" else "")
                    dados[campo] = valor
                item, _ = modelo.objects.update_or_create(id=linha["id"], defaults=dados)
                if imagem:
                    self._imagem(item, imagem[0], linha.get(imagem[1]))
            self.stdout.write(f"{tabela}: {len(linhas)}")

        for linha in self._ler("conteudo_paginas"):
            if linha["pagina"] not in PAGINAS:
                continue
            pagina, _ = Pagina.objects.get_or_create(slug=linha["pagina"])
            if linha["campo"] == "texto":
                pagina.texto = linha["valor"] or ""
                pagina.save()
            elif linha["campo"] == "banner" and linha["pagina"] == "inicio":
                self._imagem(pagina, "banner", linha["valor"])

        self.stdout.write(self.style.SUCCESS(
            f"Pronto. Imagens baixadas: {self.imagens}. Imagens não copiadas: {self.pendentes}."
        ))

    def _ler(self, tabela):
        pedido = Request(
            f"{self.url}/rest/v1/{tabela}?select=*",
            headers={"apikey": self.chave, "Authorization": f"Bearer {self.chave}"},
        )
        with urlopen(pedido, timeout=30) as resposta:
            return json.load(resposta)

    def _imagem(self, item, campo, endereco):
        # Quem ja tem imagem aqui e mantido como esta.
        if not endereco or getattr(item, campo):
            return
        # So aceita arquivos do armazenamento do proprio projeto.
        if not self.com_imagens or not endereco.startswith(f"{self.url}/storage/v1/object/public/"):
            self.pendentes += 1
            return
        nome = Path(unquote(urlsplit(endereco).path)).name
        with urlopen(endereco, timeout=60) as resposta:
            pronto = preparar_imagem(ContentFile(resposta.read(), name=nome))
        getattr(item, campo).save(pronto.name, pronto, save=True)
        self.imagens += 1
