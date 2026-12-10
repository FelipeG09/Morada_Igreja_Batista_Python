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

## Guia de entrega ao responsável

Hospedagem no PythonAnywhere (plano Developer, US$ 10 por mês em dezembro de 2026) e domínio do
Registro.br. As contas ficam no nome da igreja ou do responsável, que define as senhas e paga.

Nos exemplos, troque `USUARIO` (conta do PythonAnywhere), `DONO` (conta do GitHub) e
`seudominio.com.br`.

### 1. Transferir o código e os dados

1. No GitHub: *Settings → General → Danger Zone → Transfer ownership*. O novo dono aceita pelo
   e-mail.
2. Feche o site no computador, compacte a pasta `dados/` em `dados.zip` e entregue em particular.
   Ela **não está no GitHub** e contém as contas do painel e a chave secreta.

### 2. Instalar no PythonAnywhere

1. Crie a conta e assine o plano Developer.
2. Em *Consoles → Bash*, crie uma chave SSH e cadastre a chave pública nas chaves SSH da conta
   do GitHub (o repositório é privado):

   ```
   ssh-keygen
   cat ~/.ssh/id_*.pub
   ```

3. Baixe o projeto:

   ```
   git clone git@github.com:DONO/Morada_Igreja_Batista_Python.git morada_site
   ```

4. Na aba *Files*, envie `dados.zip` para `/home/USUARIO/morada_site/` e, no console:

   ```
   cd ~/morada_site
   unzip dados.zip && rm dados.zip
   cp .env.example .env
   ```

5. Edite o `.env` (aba *Files*):

   ```
   DJANGO_DEBUG=0
   DJANGO_HTTPS=1
   DJANGO_ALLOWED_HOSTS=www.seudominio.com.br
   DJANGO_SQLITE_WAL=0
   EMAIL_HOST=smtp.gmail.com
   EMAIL_PORT=587
   EMAIL_HOST_USER=email-da-igreja@gmail.com
   EMAIL_HOST_PASSWORD=senha-de-app
   ```

   No Gmail, `EMAIL_HOST_PASSWORD` é uma "senha de app", não a senha da conta.

6. Instale e prepare:

   ```
   mkvirtualenv --python=/usr/bin/python3.12 morada
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py collectstatic --noinput
   ```

### 3. Ligar o site

1. Na aba *Web*, crie um app para `www.seudominio.com.br` com **Manual configuration**, na mesma
   versão do Python (3.12).
2. Em *Virtualenv*, informe `morada`. Em *Source code* e *Working directory*,
   `/home/USUARIO/morada_site`.
3. Abra o arquivo WSGI indicado na aba *Web* (não o `morada/wsgi.py`) e deixe só isto:

   ```python
   import sys

   caminho = "/home/USUARIO/morada_site"
   if caminho not in sys.path:
       sys.path.insert(0, caminho)

   from morada.wsgi import application
   ```

4. Clique em **Reload**. Se der erro, veja o *Error log* na mesma aba.

O `waitress` não é usado aqui, e os arquivos estáticos já são servidos pelo próprio site.

### 4. Domínio e HTTPS

1. Registre o domínio no [Registro.br](https://registro.br) em nome da igreja.
2. No DNS, crie um registro **CNAME** `www` apontando para o endereço
   `webapp-XXXX.pythonanywhere.com` mostrado na aba *Web*.
3. Quando `http://www.seudominio.com.br` abrir, vá em *Web → Security → HTTPS certificate*,
   escolha o certificado Let's Encrypt com renovação automática e salve.
4. Ligue **Force HTTPS** e clique em **Reload**.
5. O domínio sem `www` não aceita CNAME. Para redirecioná-lo, as opções são um serviço de
   redirecionamento (a Cloudflare tem plano gratuito, usando o DNS dela) ou um segundo app pago
   no PythonAnywhere.

### 5. Conferir e encerrar

- [ ] Criar o administrador: `python manage.py criar_admin email@daigreja`.
- [ ] Testar login, envio de imagem, formulário de contato e "Esqueci minha senha".
- [ ] Desativar contas de administrador de quem não vai mais cuidar do site.
- [ ] Combinar quem faz o backup de `dados/` (mensal), quem renova o domínio e quem paga a
  hospedagem.

**Atualizar o site depois:** em um console, com o ambiente `morada` ativo (`workon morada`):

```
cd ~/morada_site
git pull
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
```

Depois, **Reload** na aba *Web*.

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
