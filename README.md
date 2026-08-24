# Clone Sites

Interface gráfica para baixar uma página web e seus recursos (imagens, estilos,
scripts e fontes) para uma pasta local.

Use somente em páginas que você tem autorização para copiar. Sites que dependem
de login, JavaScript executado no navegador ou proteções anti-automação podem não
ser reproduzidos integralmente.

## Download para Windows

**[Baixar Clone Sites para Windows (.exe)](./dist/CloneSites.exe?raw=1)**

Após o download, execute o arquivo `CloneSites.exe`. O Windows pode exibir um
aviso de segurança porque o executável não possui assinatura digital; nesse caso,
confirme a execução somente se você baixou o arquivo deste repositório.

## Download para Linux

**[Baixar Clone Sites para Linux (x86_64)](./dist/CloneSites?raw=1)**

Após o download, abra o terminal na pasta onde o arquivo foi salvo e execute:

```bash
chmod +x CloneSites
./CloneSites
```

Esse executável foi compilado para computadores Linux com arquitetura x86_64.

## Executar durante o desenvolvimento

Requer Python 3.10 ou mais recente.

```bash
python -m pip install -r requirements.txt
python clone_site_gui.py
```

O modo original pelo terminal continua disponível:

```bash
python clone_site.py https://exemplo.com ./pagina-clonada
```

## Gerar o executável para Windows

No Windows, execute `build_windows.bat` no Prompt de Comando ou
`.\build_windows.bat` no PowerShell. O arquivo final será criado em
`dist\CloneSites.exe` e abrirá sem uma janela de terminal.

O PyInstaller gera executáveis específicos para o sistema operacional. Portanto,
o `.exe` deve ser compilado no Windows; para Linux ou macOS, execute o PyInstaller
no respectivo sistema.
# page-duplicator
