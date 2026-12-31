# Site da Pendragon Kids — pendragonkids.com

Site estático. **Nada se edita à mão aqui**: as páginas saem de `gerar_site.py`,
porque as nove páginas de herói são a mesma página com dados diferentes — e são
elas o destino dos pins do Pinterest.

## Gerar

```
pip install pillow
python gerar_site.py
```

Saída em `public/`. É essa pasta que o Cloudflare Pages publica.

Os PDFs de origem ficam em `fonte/pdfs/`. O gerador copia os três para
`public/free/dl/<token>/`. **Não mude o token** em `gerar_site.py`: os e-mails
do MailerLite apontam para esses endereços.

## O que o site resolve

1. `/free/` pede o e-mail de um responsável (18+) pelo formulário do MailerLite.
   Depois da confirmação (double opt-in), o e-mail traz os botões de download;
2. cada herói tem a sua página → os pins passam a ter destino específico
   (a regra é: pin nunca aponta para a home);
3. deixa de depender de Amazon e Instagram, que são terra alugada;
4. `/privacy/` explica, em inglês e português, o que fazemos com o e-mail.

## Regras duras

- toda comunicação é dirigida ao **adulto**, nunca à criança;
- nenhum campo pede nome, idade, foto ou escola de menor;
- a inscrição é o formulário incorporado do MailerLite (conta 2895956,
  formulário `ujrnw4`). O fluxo antigo do beehiiv (`functions/subscribe.js`)
  foi removido;
- os PDFs e as folhas avulsas **não** ficam em `/downloads/`. Caminhos antigos
  redirecionam para `/free/`;
- **as 32 páginas do livro não viram brinde**.

## Publicação (Cloudflare Pages)

- build command: *(vazio)*
- output directory: `public`
- domínio: `pendragonkids.com` e `www`
- produção: branch `main` (não publicar sem o preview do responsável)
