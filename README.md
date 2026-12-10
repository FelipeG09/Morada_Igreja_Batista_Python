# Site da Morada Igreja Batista (Python / Django)

Site público e painel administrativo, com o mesmo visual e as mesmas funções da versão anterior
(Next.js + Supabase). Agora é um único programa em Python; o banco é um arquivo SQLite, que não
pausa nem depende de serviço externo.

## Rodar no computador

Precisa do Python 3.11 ou mais novo. No Windows, dê dois cliques em `iniciar-site.bat`.
Ele instala o que falta, prepara o banco e abre <http://localhost:8000>.

Pelo terminal (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python manage.py migrate
$env:DJANGO_DEBUG="1"; .venv\Scripts\python manage.py runserver
```

## Criar o administrador do painel

O painel fica em `/admin`. As senhas da versão anterior não são copiadas: crie as contas aqui.

```powershell
.venv\Scripts\python manage.py criar_admin pessoa@exemplo.com
```

O mesmo comando redefine a senha de quem já existe. No painel há "Senha" (trocar) e, na tela de
entrada, "Esqueci minha senha" (precisa do e-mail configurado no `.env`; sem isso, o link de
recuperação aparece no terminal onde o site está rodando).

## Trazer o conteúdo do site anterior

```powershell
.venv\Scripts\python manage.py importar_supabase --env ..\Morada_Igreja_Batista\.env.local
```

Com `--com-imagens`, baixa também as imagens que ainda faltam. Textos já editados aqui são
sobrescritos pelos do site anterior, então use apenas enquanto o painel novo não estiver em uso.

## Onde fica cada coisa

| Pasta | Conteúdo |
|---|---|
| `dados/` | banco (`banco.sqlite3`), imagens enviadas e chave secreta. **É o que precisa de backup.** |
| `igreja/` | modelos, telas (`views_*.py`), formulários, comandos e testes |
| `igreja/site_info.py` | nome, endereço, redes sociais, missão, visão e valores |
| `templates/` | HTML do site, do painel e das pré-visualizações |
| `static/` | CSS pronto, JavaScript, fontes e logo |
| `estilos/` | fonte do CSS (cores e fontes do tema) |
| `morada/` | configuração do Django |

## Publicar em um servidor

1. Copie o projeto (sem `.venv`) e a pasta `dados/`.
2. Crie o `.env` a partir de `.env.example`: `DJANGO_DEBUG=0`, o domínio em
   `DJANGO_ALLOWED_HOSTS` e `DJANGO_HTTPS=1`.
3. Instale e prepare:

   ```
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py collectstatic --noinput
   ```

4. Suba o programa com `waitress-serve --listen=127.0.0.1:8000 morada.wsgi:application`,
   atrás de um proxy que faça o HTTPS (Caddy, nginx ou o da própria hospedagem).

A hospedagem precisa manter os arquivos em disco entre reinícios. Planos que apagam o disco a
cada reinício perderiam o banco e as imagens.

**OneDrive:** com o site em uso, evite deixar `dados/` em uma pasta sincronizada; a sincronização
pode copiar o banco no meio de uma gravação. A variável `DJANGO_DADOS_DIR` muda o local.

## Alterar o visual

`static/css/morada.css` já vem gerado. Só é preciso gerar de novo se classes ou cores mudarem
(requer Node.js):

```
npm install postcss tailwindcss @tailwindcss/postcss
node estilos/compilar.js
```

## Testes

```
python manage.py test
```

## Antes de publicar

- Confirmar com a igreja missão, visão, valores, propósito e história (eram texto de exemplo).
- Preencher telefone e e-mail em `igreja/site_info.py` (vazios não aparecem).
- Revisar os eventos: as descrições importadas são texto de preenchimento.
