"""Testes do site: python manage.py test"""
import io
import re
import shutil
import tempfile
from datetime import date, datetime, timedelta

from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.utils import timezone
from PIL import Image

from . import arte, datas
from .links import url_http_segura
from .models import Culto, Evento, MarcoHistoria, MembroEquipe, Pagina, ServicoFixo, Usuario

IMAGENS_DE_TESTE = tempfile.mkdtemp()
SENHA = "uma-senha-so-de-teste-482"


def foto(nome="foto.png", tamanho=(3000, 1500), formato="PNG"):
    saida = io.BytesIO()
    Image.new("RGB", tamanho, (200, 160, 90)).save(saida, formato)
    return SimpleUploadedFile(nome, saida.getvalue())


class Base(TestCase):
    def setUp(self):
        cache.clear()
        self.admin = Usuario.objects.create_user("admin@teste.local", SENHA, is_staff=True)

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(IMAGENS_DE_TESTE, ignore_errors=True)

    def logar(self):
        self.client.force_login(self.admin)


class PaginasPublicas(Base):
    def test_paginas_abrem_sem_nenhum_conteudo(self):
        for rota in ["/", "/cultos", "/eventos", "/sobre", "/contato"]:
            with self.subTest(rota=rota):
                self.assertEqual(self.client.get(rota).status_code, 200)

    def test_pagina_inexistente_usa_a_tela_404(self):
        for rota in ["/nada", "/eventos/00000000-0000-0000-0000-000000000000", "/eventos/abc"]:
            with self.subTest(rota=rota):
                self.assertContains(self.client.get(rota), "Não encontramos esta página", status_code=404)

    def test_eventos_passados_saem_da_lista_mas_o_link_continua(self):
        hoje = timezone.localdate()
        Evento.objects.create(titulo="Ja foi", data=hoje - timedelta(days=1))
        Evento.objects.create(titulo="Vem ai", data=hoje + timedelta(days=1))
        Evento.objects.create(titulo="Sem data")
        resposta = self.client.get("/eventos")
        self.assertNotContains(resposta, "Ja foi")
        self.assertLess(resposta.content.index(b"Vem ai"), resposta.content.index(b"Sem data"))
        passado = Evento.objects.get(titulo="Ja foi")
        self.assertContains(self.client.get(f"/eventos/{passado.id}"), "Este evento já aconteceu")

    def test_cultos_so_vira_link_o_que_e_http(self):
        agora = timezone.now()
        Culto.objects.create(titulo="Ruim", data_hora=agora + timedelta(days=1), link_youtube="javascript:alert(1)")
        Culto.objects.create(titulo="Bom", data_hora=agora - timedelta(days=1), link_youtube="https://youtu.be/x")
        resposta = self.client.get("/cultos")
        self.assertNotContains(resposta, "javascript:alert")
        self.assertContains(resposta, "Link da transmissão em breve")
        self.assertContains(resposta, 'href="https://youtu.be/x"')

    def test_limite_de_gravacoes(self):
        for dias in range(1, 11):
            Culto.objects.create(titulo=f"Gravacao {dias:02d}", data_hora=timezone.now() - timedelta(days=dias))
        resumida = self.client.get("/cultos")
        self.assertContains(resumida, "Ver todas as gravações")
        self.assertNotContains(resumida, "Gravacao 09")
        self.assertContains(self.client.get("/cultos?gravacoes=todas"), "Gravacao 10")

    def test_conteudo_digitado_e_escapado(self):
        Pagina.objects.create(slug="inicio", texto="<script>alert(1)</script>")
        self.assertNotContains(self.client.get("/"), "<script>alert(1)")

    def test_cabecalhos_de_seguranca(self):
        resposta = self.client.get("/")
        self.assertIn("script-src 'self';", resposta["Content-Security-Policy"])
        self.assertEqual(resposta["X-Frame-Options"], "SAMEORIGIN")
        self.assertEqual(resposta["X-Content-Type-Options"], "nosniff")

    def test_paginas_nao_tem_script_embutido(self):
        """A politica de seguranca bloqueia script dentro do HTML."""
        self.logar()
        for rota in ["/", "/sobre", "/admin", "/admin/eventos", "/admin/conteudo"]:
            html = self.client.get(rota).content.decode()
            self.assertIsNone(re.search(r"<script(?![^>]*\bsrc=)|\son[a-z]+=", html), rota)


class Acesso(Base):
    def test_painel_exige_login(self):
        for rota in ["/admin", "/admin/eventos", "/admin/conteudo", "/admin/equipe", "/preview/membro",
                     "/admin/senha/alterar"]:
            with self.subTest(rota=rota):
                self.assertRedirects(self.client.get(rota), "/admin/login", fetch_redirect_response=False)

    def test_conta_sem_permissao_nao_entra(self):
        Usuario.objects.create_user("comum@teste.local", SENHA)
        resposta = self.client.post("/admin/login", {"email": "comum@teste.local", "senha": SENHA})
        self.assertContains(resposta, "não tem permissão de administrador")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_aceita_email_com_maiusculas(self):
        resposta = self.client.post("/admin/login", {"email": "Admin@Teste.local ", "senha": SENHA})
        self.assertRedirects(resposta, "/admin")

    def test_muitas_tentativas_bloqueiam(self):
        for _ in range(10):
            self.client.post("/admin/login", {"email": "admin@teste.local", "senha": "errada"})
        resposta = self.client.post("/admin/login", {"email": "admin@teste.local", "senha": SENHA})
        self.assertContains(resposta, "Muitas tentativas")

    def test_formularios_exigem_token_csrf(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.admin)
        self.assertEqual(cliente.post("/admin/cultos", {"titulo": "x"}).status_code, 403)

    def test_recuperar_senha_do_email_ao_novo_login(self):
        self.client.post("/admin/senha/recuperar", {"email": "admin@teste.local"})
        self.assertEqual(len(mail.outbox), 1)
        link = re.search(r"/admin/senha/nova/\S+", mail.outbox[0].body).group()
        formulario = self.client.get(link, follow=True)
        destino = formulario.redirect_chain[-1][0]
        nova = "outra-senha-de-teste-915"
        self.assertRedirects(
            self.client.post(destino, {"new_password1": nova, "new_password2": nova}), "/admin/login"
        )
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.check_password(nova))

    def test_recuperar_senha_nao_revela_quem_tem_conta(self):
        resposta = self.client.post("/admin/senha/recuperar", {"email": "ninguem@teste.local"})
        self.assertContains(resposta, "Se o e-mail informado tiver uma conta")
        self.assertEqual(len(mail.outbox), 0)


@override_settings(MEDIA_ROOT=IMAGENS_DE_TESTE)
class Painel(Base):
    def setUp(self):
        super().setUp()
        self.logar()

    def test_todas_as_telas_abrem_com_dados(self):
        itens = {
            "cultos": Culto.objects.create(titulo="C", data_hora=timezone.now()),
            "cultos-fixos": ServicoFixo.objects.create(nome="S", dia_semana="Domingo", horario="19:30"),
            "eventos": Evento.objects.create(titulo="E", data=date(2030, 1, 2), cep="17511350"),
            "equipe": MembroEquipe.objects.create(nome="Ana Souza", cargo="Líder"),
            "historia": MarcoHistoria.objects.create(ano="2010", titulo="Inicio"),
        }
        for rota in ["/admin", "/admin/conteudo"]:
            self.assertEqual(self.client.get(rota).status_code, 200)
        for secao, item in itens.items():
            with self.subTest(secao=secao):
                self.assertEqual(self.client.get(f"/admin/{secao}").status_code, 200)
                self.assertContains(self.client.get(f"/admin/{secao}?editar={item.id}"), f'value="{item.id}"')
        self.assertContains(self.client.get(f"/admin/eventos?editar={itens['eventos'].id}"), "17511-350")
        self.assertEqual(self.client.get("/admin/eventos?editar=abc").status_code, 404)
        self.assertEqual(self.client.get("/admin/nada").status_code, 404)

    def test_criar_editar_e_excluir_cada_cadastro(self):
        casos = [
            ("cultos", Culto, {"titulo": "Culto", "data_hora": "2030-01-06T19:30", "link_youtube": ""}, "titulo"),
            ("cultos-fixos", ServicoFixo, {"nome": "Celebração", "dia_semana": "Domingo", "horario": "19:30",
                                           "destaques": "Louvor\n\nPalavra", "ordem": ""}, "nome"),
            ("eventos", Evento, {"titulo": "Retiro", "data": "", "cep": "17511-350"}, "titulo"),
            ("equipe", MembroEquipe, {"nome": "Ana", "cargo": "Líder", "ordem": "1"}, "nome"),
            ("historia", MarcoHistoria, {"ano": "2010", "titulo": "Começo", "ordem": "1"}, "titulo"),
        ]
        for secao, modelo, dados, campo in casos:
            with self.subTest(secao=secao):
                self.assertRedirects(self.client.post(f"/admin/{secao}", dados), f"/admin/{secao}")
                item = modelo.objects.get()
                self.client.post(f"/admin/{secao}", {**dados, "id": str(item.id), campo: "Novo nome"})
                self.assertEqual(modelo.objects.count(), 1)
                self.assertEqual(getattr(modelo.objects.get(), campo), "Novo nome")
                self.assertEqual(self.client.get(f"/admin/{secao}/{item.id}/excluir").status_code, 405)
                self.client.post(f"/admin/{secao}/{item.id}/excluir")
                self.assertEqual(modelo.objects.count(), 0)

    def test_horario_do_culto_e_o_de_brasilia(self):
        self.client.post("/admin/cultos", {"titulo": "Culto", "data_hora": "2030-01-06T19:30"})
        culto = Culto.objects.get()
        self.assertEqual(datas.culto_hora(culto.data_hora), "19:30")
        self.assertContains(self.client.get(f"/admin/cultos?editar={culto.id}"), "2030-01-06T19:30")

    def test_mensagens_de_validacao(self):
        self.assertContains(self.client.post("/admin/cultos", {}), "Preencha título e data/hora.")
        resposta = self.client.post("/admin/cultos", {"titulo": "x", "data_hora": "2030-01-01T10:00",
                                                      "link_youtube": "javascript:alert(1)"})
        self.assertContains(resposta, "precisa começar com https://")
        self.assertContains(self.client.post("/admin/equipe", {"nome": "x"}), "Preencha nome e cargo.")
        self.assertEqual(Culto.objects.count() + MembroEquipe.objects.count(), 0)

    def test_imagem_e_reduzida_convertida_mantida_e_removida(self):
        self.client.post("/admin/eventos", {"titulo": "Retiro", "imagem_capa": foto()})
        evento = Evento.objects.get()
        self.assertTrue(evento.imagem_capa.name.endswith(".webp"))
        self.assertEqual((evento.imagem_capa.width, evento.imagem_capa.height), (1920, 960))
        nome = evento.imagem_capa.name
        self.client.post("/admin/eventos", {"id": str(evento.id), "titulo": "Retiro 2"})
        self.assertEqual(Evento.objects.get().imagem_capa.name, nome)
        self.client.post("/admin/eventos", {"id": str(evento.id), "titulo": "Retiro", "remover_imagem_capa": "1"})
        self.assertFalse(Evento.objects.get().imagem_capa)

    def test_arquivo_que_nao_e_imagem_e_recusado(self):
        falso = SimpleUploadedFile("foto.jpg", b"<script>alert(1)</script>")
        resposta = self.client.post("/admin/equipe", {"nome": "x", "cargo": "y", "foto": falso})
        self.assertContains(resposta, "Envie uma imagem JPEG, PNG ou WebP.")
        gif = foto("a.gif", (10, 10), "GIF")
        self.assertContains(self.client.post("/admin/equipe", {"nome": "x", "cargo": "y", "foto": gif}), "Envie uma imagem")
        self.assertEqual(MembroEquipe.objects.count(), 0)

    def test_salvar_conteudo_e_banner(self):
        resposta = self.client.post("/admin/conteudo", {"pagina": "inicio", "texto": "Olá", "banner": foto()})
        self.assertRedirects(resposta, "/admin/conteudo#secao-inicio", fetch_redirect_response=False)
        self.assertContains(self.client.get("/admin/conteudo"), "Conteúdo de Início salvo.")
        pagina = Pagina.objects.get(slug="inicio")
        self.assertContains(self.client.get("/"), pagina.banner.url)
        self.assertEqual(self.client.get(pagina.banner.url).status_code, 200)
        self.assertEqual(self.client.post("/admin/conteudo", {"pagina": "outra"}).status_code, 404)

    def test_pre_visualizacao_nao_salva_nada(self):
        casos = {"hero-inicio": "texto", "hero-cultos": "texto", "hero-sobre": "texto",
                 "evento": "titulo", "membro": "nome"}
        for tipo, campo in casos.items():
            with self.subTest(tipo=tipo):
                self.assertContains(self.client.post(f"/preview/{tipo}", {campo: "Prévia XYZ"}), "Prévia XYZ")
                self.assertEqual(self.client.get(f"/preview/{tipo}").status_code, 200)
        self.assertEqual(self.client.post("/preview/evento", {"data": "2030-13-45"}).status_code, 200)
        self.assertEqual(self.client.get("/preview/nada").status_code, 404)
        self.assertEqual(Evento.objects.count() + Pagina.objects.count(), 0)

    def test_nao_serve_arquivos_fora_da_pasta_de_imagens(self):
        for caminho in ["/media/../chave_secreta.txt", "/media/%2e%2e/banco.sqlite3"]:
            self.assertIn(self.client.get(caminho).status_code, (400, 404), caminho)


class Utilidades(TestCase):
    def test_datas_em_portugues(self):
        self.assertEqual(datas.evento_curta(date(2026, 10, 2)), "02 de out.")
        self.assertEqual(datas.evento_longa(date(2026, 10, 2)), "Sexta-feira, 2 de outubro de 2026")
        momento = timezone.make_aware(datetime(2026, 9, 27, 19, 30))
        self.assertEqual(datas.culto_proximo(momento), "domingo, 27 de setembro às 19:30")
        self.assertEqual(datas.data_hora_curta(momento), "27/09/2026, 19:30")

    def test_links(self):
        self.assertTrue(url_http_segura("https://youtube.com/x"))
        for ruim in ["javascript:alert(1)", "data:text/html,x", "//site.com", "https://", "http://[", ""]:
            self.assertEqual(url_http_segura(ruim), "", ruim)

    def test_arte_e_sempre_a_mesma(self):
        self.assertEqual(len(arte.respingos("sobre")), 90)
        self.assertNotEqual(arte.respingos("sobre"), arte.respingos("contato"))
