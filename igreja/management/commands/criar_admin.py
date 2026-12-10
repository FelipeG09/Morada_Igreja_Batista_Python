"""python manage.py criar_admin pessoa@exemplo.com  (pede a senha no terminal)"""
from getpass import getpass

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from igreja.models import Usuario


class Command(BaseCommand):
    help = "Cria um administrador do painel, ou redefine a senha de um existente."

    def add_arguments(self, parser):
        parser.add_argument("email")

    def handle(self, *args, email, **opcoes):
        email = email.strip().lower()
        senha = getpass("Senha: ")
        if senha != getpass("Repita a senha: "):
            raise CommandError("As senhas não são iguais.")
        usuario = Usuario.objects.filter(email=email).first() or Usuario(email=email)
        try:
            validate_password(senha, usuario)
        except ValidationError as erro:
            raise CommandError(" ".join(erro.messages)) from erro
        usuario.is_staff = usuario.is_active = True
        usuario.set_password(senha)
        usuario.save()
        self.stdout.write(self.style.SUCCESS(f"Administrador {email} pronto."))
