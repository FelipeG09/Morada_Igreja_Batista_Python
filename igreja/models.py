"""Tabelas do site. Os ids sao UUID, como no banco anterior (links de eventos continuam validos)."""
import uuid

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models

from .imagens import caminho_imagem


class GerenteUsuarios(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError("Informe o e-mail.")
        usuario = self.model(email=email.strip().lower(), **extra)
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def create_superuser(self, email, password=None, **extra):
        extra.update(is_staff=True, is_superuser=True)
        return self.create_user(email, password, **extra)

    def get_by_natural_key(self, email):
        return self.get(email__iexact=email)


class Usuario(AbstractBaseUser, PermissionsMixin):
    """Conta do painel. Administrador = is_staff."""

    email = models.EmailField("e-mail", unique=True)
    is_staff = models.BooleanField("administrador", default=False)
    is_active = models.BooleanField("ativo", default=True)

    objects = GerenteUsuarios()
    USERNAME_FIELD = "email"

    def __str__(self):
        return self.email


class ComId(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class Pagina(models.Model):
    """Texto de introducao (e banner da Inicio) de cada pagina."""

    slug = models.CharField(primary_key=True, max_length=20)
    texto = models.TextField(blank=True)
    banner = models.ImageField(upload_to=caminho_imagem, blank=True)

    def __str__(self):
        return self.slug


class Culto(ComId):
    titulo = models.CharField(max_length=200)
    data_hora = models.DateTimeField()
    link_youtube = models.CharField(max_length=500, blank=True)

    def __str__(self):
        return self.titulo


class ServicoFixo(ComId):
    nome = models.CharField(max_length=200)
    dia_semana = models.CharField(max_length=20)
    horario = models.CharField(max_length=10)
    duracao_minutos = models.PositiveIntegerField(null=True, blank=True)
    descricao = models.TextField(blank=True)
    destaques = models.JSONField(default=list, blank=True)
    ordem = models.IntegerField(default=0)

    class Meta:
        ordering = ["ordem", "nome"]

    def __str__(self):
        return self.nome


class Evento(ComId):
    titulo = models.CharField(max_length=200)
    descricao = models.TextField(blank=True)
    data = models.DateField(null=True, blank=True)
    horario = models.CharField(max_length=10, blank=True)
    cep = models.CharField(max_length=8, blank=True)
    numero = models.CharField(max_length=20, blank=True)
    local = models.CharField(max_length=300, blank=True)
    valores = models.CharField(max_length=100, blank=True)
    imagem_capa = models.ImageField(upload_to=caminho_imagem, blank=True)

    def __str__(self):
        return self.titulo


class MembroEquipe(ComId):
    nome = models.CharField(max_length=200)
    cargo = models.CharField(max_length=200)
    bio = models.TextField(blank=True)
    foto = models.ImageField(upload_to=caminho_imagem, blank=True)
    ordem = models.IntegerField(default=0)

    class Meta:
        ordering = ["ordem", "nome"]

    @property
    def iniciais(self):
        return "".join(parte[0].upper() for parte in self.nome.split()[:2])

    def __str__(self):
        return self.nome


class MarcoHistoria(ComId):
    ano = models.CharField(max_length=20)
    titulo = models.CharField(max_length=200)
    descricao = models.TextField(blank=True)
    ordem = models.IntegerField(default=0)

    class Meta:
        ordering = ["ordem", "ano"]

    def __str__(self):
        return self.titulo
