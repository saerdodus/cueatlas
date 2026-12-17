<p align="center">
  <a href="../../README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <strong>Português (Brasil)</strong> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="../../docs/assets/cover.webp" alt="CueAtlas" width="100%">
</p>

<h3 align="center">Encontre a resposta e reveja a cena que a comprova.</h3>

<p align="center">
  <a href="https://saerdodus.github.io/cueatlas/"><strong>▶ Testar a demo</strong></a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/CueAtlas-demo.html">Baixar HTML</a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/cueatlas-skill.zip">Skill ZIP</a> &nbsp;·&nbsp; <a href="../../examples/notes.md">Ver notas</a> &nbsp;·&nbsp; <a href="../../skills/cueatlas/references/commands.md">Comandos</a> &nbsp;·&nbsp; <a href="../../LICENSE">MIT</a>
</p>

O CueAtlas transforma tutoriais, aulas e gravações em uma base de conhecimento local com busca. Abra o trecho citado em uma nota e siga os links até outra fonte, um teste que falhou ou uma correção.

> [!IMPORTANT]
> Projetado para **GPT 6.3 e modelos mais recentes**. A skill pode não funcionar corretamente se o modelo ou o aplicativo não tiver **compreensão nativa de vídeo**. A demonstração, a busca local e a exportação funcionam sem um modelo.

## Por que o marcador passou de 100%?

Abra a demonstração online ou baixe o HTML e abra o arquivo no navegador. Clique em **Play 00:04–00:08**. Em `00:06.125`, o marcador laranja indica **110,0%** e o verde-azulado, **92,5%**. O vídeo inteiro dura 12 segundos.

[![Leitor do CueAtlas com duas curvas de movimento, um trecho de quatro segundos e as evidências da nota](../../docs/assets/library.jpg)](https://saerdodus.github.io/cueatlas/)

Siga o link de `overshoot` para `back-test`. A primeira curva ultrapassa o limite em um teste com 1.001 pontos. Abra `cubic-test` para ver outra curva passar no mesmo teste. A análise de design explica por que uma animação decorativa e uma barra de progresso têm restrições diferentes.

## Como usar no Codex

Cole a instrução abaixo no Codex. A skill já inclui os scripts em Python.

```text
$skill-installer Instale a skill de
https://github.com/saerdodus/cueatlas/tree/main/skills/cueatlas
```

Na próxima mensagem, indique o caminho da gravação e o que você quer descobrir.

> Use $cueatlas para estudar os vídeos de ./workshop. Em que momentos os dois instrutores divergem sobre as curvas de aceleração? Reproduza os dois trechos, registre as condições de cada recomendação e exporte uma base de conhecimento com busca. Mostre o que ainda falta verificar.

## Teste pela linha de comando

A demonstração exige apenas **Python 3.11+** e a biblioteca padrão. Dispensa chave de API, download de modelos e FFmpeg.

```sh
git clone https://github.com/saerdodus/cueatlas.git
cd cueatlas
python cue.py demo
python cue.py --root cueatlas-demo search "overshoot"
python cue.py --root cueatlas-demo get back-test
```

Abra `cueatlas-demo/index.html`. A mesma pasta contém `notes.md` e `notes.json`. Os controles estão disponíveis em inglês e chinês. As notas preservam o idioma original.

## Use sua própria gravação

Substitua os caminhos pelos dos seus arquivos. Use FFmpeg ou FFprobe para ler a duração ou informe um valor conhecido com `--duration SEGUNDOS`. Se não houver legendas, omita `--captions` e o caminho da legenda.

```sh
python cue.py ingest workshop.mp4 --id workshop --captions workshop.vtt
python cue.py search --raw "easing" --source workshop
python cue.py progress workshop
python cue.py export
```

`ingest` registra o arquivo. A primeira busca indexa as legendas fornecidas. A skill ou uma pessoa assiste aos trechos relevantes e escreve as notas. A ferramenta registra separadamente as legendas disponíveis, o áudio processado, os trechos citados e os intervalos revisados.

[Escreva sua primeira nota com o vídeo de exemplo →](../../examples/README.md#write-your-own-note)

## E se faltar uma ferramenta?

Se um rótulo pequeno afetar a resposta, a skill confere o quadro original e as ferramentas disponíveis. Se a dúvida continuar, pede apenas o recurso necessário, explica os downloads ou a transferência de dados e oferece uma alternativa. Após a autorização, testa o recurso em uma amostra. Enquanto aguarda, pode revisar outros trechos.

```sh
python cue.py doctor native-video capture ocr
python cue.py tools list --pending
```

`doctor` detecta ferramentas. `tools brief ID` prepara um pedido para a conversa atual. O histórico permanece disponível na troca de revisores. Registrar o pedido não instala programas, envia mensagens nem concede permissões.

## Arquivos locais e compartilhamento

A biblioteca fica em `.cueatlas/` por padrão. Os originais permanecem no lugar. As exportações podem incluir caminhos, legendas e nomes. `export --portable` remove os links de mídia gerados e preserva o texto. Confira o resultado antes de compartilhar e verifique como o aplicativo trata os dados antes de abrir uma gravação privada.

---

[SKILL.md](../../skills/cueatlas/SKILL.md) · [Evidências e testes](../../skills/cueatlas/references/evidence.md) · [Retomar a revisão](../../skills/cueatlas/references/review.md) · [Ferramentas opcionais](../../skills/cueatlas/references/tools.md) · [Como contribuir](../../CONTRIBUTING.md) · [MIT © saerdodus](../../LICENSE)
