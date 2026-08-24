<p align="center">
  <img src="assets/logo.svg" width="160" alt="Logo do Clone Sites">
</p>

<h1 align="center">Clone Sites</h1>

<p align="center">
  Interface gráfica para baixar uma página web e seus recursos — imagens, estilos,
  scripts e fontes — para uma pasta local.
</p>

<p align="center">
  <img alt="Licença" src="https://img.shields.io/badge/licença-MIT-blue.svg">
  <img alt="Python" src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="Plataformas" src="https://img.shields.io/badge/plataformas-Windows%20%7C%20Linux-lightgrey">
  <img alt="Status" src="https://img.shields.io/badge/status-ativo-brightgreen">
</p>

---

## ⚠️ Aviso de uso

Use somente em páginas que você tem autorização para copiar. Sites que dependem
de login, JavaScript executado no navegador ou proteções anti-automação podem não
ser reproduzidos integralmente.

## ✨ Sobre o projeto

O **Clone Sites** baixa uma página web e organiza localmente todos os recursos
necessários para visualizá-la offline: HTML, imagens, folhas de estilo, scripts
e fontes. Possui uma interface gráfica simples e também pode ser usado direto
pelo terminal.

## 📦 Executando os binários

**Windows** — após o download, execute o arquivo `CloneSites.exe`. O Windows
pode exibir um aviso de segurança porque o executável não possui assinatura
digital; nesse caso, confirme a execução somente se você baixou o arquivo
deste repositório.

**Linux (x86_64)** — após o download, abra o terminal na pasta onde o arquivo
foi salvo e execute:

```bash
chmod +x CloneSites
./CloneSites
```

## 🖥️ Executar durante o desenvolvimento

Requer **Python 3.10** ou mais recente.

```bash
python -m pip install -r requirements.txt
python clone_site_gui.py
```

O modo original pelo terminal continua disponível:

```bash
python clone_site.py https://exemplo.com ./pagina-clonada
```

## 🛠️ Gerar o executável para Windows

No Windows, execute `build_windows.bat` no Prompt de Comando ou
`.\build_windows.bat` no PowerShell. O arquivo final será criado em
`dist\CloneSites.exe` e abrirá sem uma janela de terminal.

> O PyInstaller gera executáveis específicos para o sistema operacional.
> Portanto, o `.exe` deve ser compilado no Windows; para Linux ou macOS,
> execute o PyInstaller no respectivo sistema.

## 📄 Licença

Este projeto está licenciado sob os termos da licença **MIT**. Veja o arquivo
[LICENSE](./LICENSE) para mais detalhes.

---

## Download

- [⬇️ Baixar para Windows (.exe)](https://github.com/LucasFerrDev/page-duplicator/raw/refs/heads/main/dist/CloneSites.exe)
- [⬇️ Baixar para Linux (x86_64)](https://github.com/LucasFerrDev/page-duplicator/raw/refs/heads/main/dist/CloneSites)
