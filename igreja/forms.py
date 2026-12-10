"""Formularios do painel, com as mesmas validacoes e mensagens do site anterior."""
from django import forms
from django.core.files.uploadedfile import UploadedFile

from .imagens import preparar_imagem
from .links import url_http_segura
from .models import Culto, Evento, MarcoHistoria, MembroEquipe, Pagina, ServicoFixo

DIAS_DA_SEMANA = ["Domingo", "Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado"]


class _ComImagem(forms.ModelForm):
    """Campo de imagem com "trocar" e "remover" (remover_<campo>=1)."""

    campo_imagem = ""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # FileField simples: a validacao completa fica em preparar_imagem.
        self.fields[self.campo_imagem] = forms.FileField(required=False)

    def clean(self):
        dados = super().clean()
        nome = self.campo_imagem
        valor = dados.get(nome)
        if isinstance(valor, UploadedFile):
            try:
                dados[nome] = preparar_imagem(valor)
            except forms.ValidationError as erro:
                self.add_error(nome, erro)
        elif self.data.get(f"remover_{nome}") == "1":
            dados[nome] = False  # o Django limpa o campo
        else:
            dados[nome] = None  # mantem a imagem atual
        return dados


class CultoForm(forms.ModelForm):
    class Meta:
        model = Culto
        fields = ["titulo", "data_hora", "link_youtube"]
        error_messages = {c: {"required": "Preencha título e data/hora."} for c in ("titulo", "data_hora")}

    def clean_link_youtube(self):
        link = self.cleaned_data["link_youtube"].strip()
        if link and not url_http_segura(link):
            raise forms.ValidationError("O link do YouTube precisa começar com https://")
        return link


class ServicoFixoForm(forms.ModelForm):
    dia_semana = forms.ChoiceField(choices=[(d, d) for d in DIAS_DA_SEMANA])
    destaques = forms.CharField(required=False, widget=forms.Textarea)
    ordem = forms.IntegerField(required=False)

    class Meta:
        model = ServicoFixo
        fields = ["nome", "dia_semana", "horario", "duracao_minutos", "descricao", "ordem"]
        error_messages = {c: {"required": "Preencha nome, dia da semana e horário."} for c in ("nome", "horario")}

    def clean_ordem(self):
        return self.cleaned_data["ordem"] or 0

    def save(self, commit=True):
        self.instance.destaques = [
            linha.strip() for linha in self.cleaned_data["destaques"].splitlines() if linha.strip()
        ]
        return super().save(commit)


class EventoForm(_ComImagem):
    campo_imagem = "imagem_capa"
    cep = forms.CharField(required=False)

    class Meta:
        model = Evento
        fields = ["titulo", "descricao", "data", "horario", "cep", "numero", "local", "valores", "imagem_capa"]
        error_messages = {"titulo": {"required": "Preencha o título do evento."}}

    def clean_cep(self):
        return "".join(c for c in self.cleaned_data["cep"] if c.isdigit())[:8]


class MembroForm(_ComImagem):
    campo_imagem = "foto"
    ordem = forms.IntegerField(required=False)

    class Meta:
        model = MembroEquipe
        fields = ["nome", "cargo", "bio", "foto", "ordem"]
        error_messages = {c: {"required": "Preencha nome e cargo."} for c in ("nome", "cargo")}

    def clean_ordem(self):
        return self.cleaned_data["ordem"] or 0


class MarcoForm(forms.ModelForm):
    ordem = forms.IntegerField(required=False)

    class Meta:
        model = MarcoHistoria
        fields = ["ano", "titulo", "descricao", "ordem"]
        error_messages = {c: {"required": "Preencha o ano e o título do marco."} for c in ("ano", "titulo")}

    def clean_ordem(self):
        return self.cleaned_data["ordem"] or 0


class PaginaForm(_ComImagem):
    campo_imagem = "banner"

    class Meta:
        model = Pagina
        fields = ["texto", "banner"]
