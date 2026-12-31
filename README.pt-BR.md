<p align="center">
  <img src="docs/banner.pt-BR.svg" width="100%" alt="AI Usage Monitor — Suas cotas de IA em um só olhar.">
</p>

<p align="center"><a href="README.md">English</a> · <strong>Português do Brasil</strong></p>

<p align="center">
  <img src="https://img.shields.io/badge/Windows-1864AB?style=flat-square" alt="Windows">
  <img src="https://img.shields.io/badge/WSL-334155?style=flat-square" alt="WSL">
  <img src="https://img.shields.io/badge/Python-3.10%2B-306998?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/C%23-7044A3?style=flat-square" alt="C#">
</p>

<p align="center">Painel local de saldo das cotas de Claude Code, Antigravity e Codex com widget opcional para Windows. Projeto independente. Cada pessoa usa as próprias contas.</p>

## Como funciona

Passe o mouse na aba lateral para comparar o saldo das janelas de 5 horas e 7 dias. Clique em um cartão para abrir o painel completo. As capturas usam dados fictícios.

<img src="docs/widget.png" alt="Widget do Windows com quatro cartões de cotas" width="400">

No exemplo, o Codex tem 18% disponíveis na janela de 5 horas e 54% na semana. O painel mostra a fonte da leitura e a próxima renovação em horário de Brasília, quando disponível.

![Painel local com cotas do Claude Code, Antigravity e Codex](docs/painel.png)

## Como usar

1. No Windows com Ubuntu no WSL, use Python 3.10 ou superior e Bash. Extraia o projeto em uma pasta local.
2. Instale e autentique apenas os serviços desejados nos seus aplicativos oficiais. O monitor procura Codex no PATH ou no aplicativo do Windows. Claude Code e Antigravity devem estar em ~/.local/bin/claude e ~/.local/bin/agy no Ubuntu.
3. Extraia o ZIP em uma pasta local gravável do Windows. Com o Ubuntu como distribuição padrão do WSL, abra `widget.cmd` pelo Explorador. A primeira execução usa o compilador do .NET Framework 4.x de 64 bits e cria `MonitorWidget.exe` nessa pasta. Mantenha os arquivos juntos.
4. A cada reinicialização, abra `widget.cmd` ou crie um atalho para ele. O widget verifica o painel em http://127.0.0.1:8767, inicia o servidor em segundo plano se necessário e aguarda a resposta. Reabra o mesmo atalho se a conexão cair. Isso não configura início automático com o Windows.

**Atualização** — Feche o widget anterior pela bandeja, extraia a versão nova em outra pasta e atualize o atalho. Se atualizou com Git, feche o widget e remova apenas o executável gerado na pasta do projeto para recompilar. Preserve a pasta `data/` se quiser manter o histórico.

**Somente navegador ou diagnóstico** — No Ubuntu, execute `bash iniciar.sh` na pasta do projeto, mantenha o terminal aberto e acesse http://localhost:8767. Ctrl+C encerra esse servidor manual. Sair do widget não encerra o servidor em segundo plano. Se a conexão falhar, confira a distribuição padrão do WSL e a porta 8767.

Passe o mouse na aba direita para abrir. Clique fora para recolher. Para fechar, use o menu do ícone perto do relógio. O widget consulta o painel a cada 15 segundos.

## Fontes e limites

- Codex consulta account/rateLimits/read a cada minuto. A cota exibida é do Codex.
- Antigravity consulta agy usage --json a cada dez minutos.
- Claude Code usa /usage em terminal temporário a cada dez minutos. A leitura depende do formato em inglês e do fuso America/Sao_Paulo. Mudanças na CLI podem interromper a coleta.
- Abaixo ou igual a 20% o indicador fica amarelo e a 10% fica vermelho. Leituras com mais de 15 minutos ficam desatualizadas. Sem leitura não significa saldo integral.

## Privacidade

O servidor escuta em 127.0.0.1 sem autenticação. Outros processos locais podem consultar o painel. Não exponha a porta à rede. As CLIs consultam os respectivos provedores com as sessões locais. Nunca compartilhe credenciais ou arquivos de configuração. O histórico local em data/ contém saldos, horários e fontes. Para redistribuir use um arquivo do Git, nunca a pasta de trabalho com os dados.

## Testes

Execute `python3 -m unittest` no Ubuntu. Os testes usam dados fictícios e não exigem login.
