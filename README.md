<div align="center">

# Music Tagger Z

**Fix the tags of your music in one pass.** It guesses title and artist from the filename, you review and correct, then it writes the tags - without ever touching the audio.

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Platforms](https://img.shields.io/badge/platform-Windows%20%7C%20Linux-lightgrey)
![Version](https://img.shields.io/badge/version-1.0-7c6af7)
![Languages](https://img.shields.io/badge/UI-EN%20%7C%20PT--BR-f76ac8)

**[English](#en)** &nbsp;|&nbsp; **[Português (BR)](#pt)**

<img width="1328" height="880" alt="screenshot-light-pt" src="https://github.com/user-attachments/assets/2900d8db-8d04-4bb3-97e1-586b95eea8c3" />
<img width="1238" height="880" alt="screenshot-dark-en" src="https://github.com/user-attachments/assets/16b44a20-8f8c-4c33-98c4-5bc7fbee69d7" />

</div>

---

<a id="en"></a>

## English

### What it does

Music Tagger Z writes **Title**, **Artist(s)**, **Album** and **Album artist** into your music files, and can also set a **cover image** on many files at once. Most files already carry the information in their name (`Artist - Title.mp3`), so the program reads it from there, shows you what it understood, and lets you fix anything it got wrong **before** a single byte is written.

### Features

- **Guesses from the filename** - `Artist - Title`, `Title - Artist` (auto-detected per batch), `01 - Artist - Title`, `Artist_-_Title`, `feat.` guests, `(Official Video)` junk and more.
- **Review before saving** - guessed values are shown in gold. Edit them, **swap** title/artist with one click, **guess again** or **revert**.
- **Many files at once** - set the album and album artist for a whole folder in one go.
- **Safe by design** - tags are written to a temporary copy, verified, and only then swapped in. The audio data is checked to be identical. Optional backups of every original.
- **Everything else is preserved** - lyrics, track numbers, ReplayGain and any other tag stay as they are, and existing cover art is only replaced when you apply a new cover. Empty fields are never written.
- **Subfolders** - tick *Include subfolders* and the list rescans by itself.
- **Cover images** - choose a JPEG or PNG and apply it as the front cover of the selected files. The **cover box** next to the editor always shows the cover of the selected file, and resting the mouse on any row pops up a larger **preview** of its cover without selecting it (both also show the new cover waiting to be saved).
- **A list that remembers your layout** - play a file from its row, right-click to show it in your file manager, drag rows to reorder, click a heading to sort, drag a heading to move a column and drag its border to resize it. **Column order and widths are saved** in the `.ini` file.
- **Bilingual and themed** - English / Brazilian Portuguese, dark / light theme, native KDE file dialogs.
- **One file, one dependency** - `music_tagger_z.py` + [`mutagen`](https://mutagen.readthedocs.io/). [Pillow](https://python-pillow.org/) is optional and only used for the cover previews.

### Supported formats

| Format | Extensions | Audio integrity check before replacing the file |
|---|---|---|
| MP3 (ID3v2.3 / v2.4) | `.mp3` | Byte-for-byte (SHA-256 of the audio data) |
| FLAC | `.flac` | Byte-for-byte (SHA-256 of the audio frames) |
| MPEG-4 audio | `.m4a`, `.mp4` | Byte-for-byte (SHA-256 of the media data) |
| Ogg Vorbis / Opus | `.ogg`, `.oga`, `.opus` | Duration, sample rate, channels and tag read-back |
| Windows Media Audio | `.wma` | Duration, sample rate, channels and tag read-back |

### Quick start

**Linux (BigLinux / KDE and others)**

```bash
git clone https://github.com/Ium101/Music-Tagger-Z.git
cd Music-Tagger-Z
chmod +x build.sh
./build.sh
```

`build.sh` installs `mutagen` (and the optional Pillow) for your user, creates an application-menu entry and a Desktop shortcut, and leaves nothing else in the folder. No compiling, no virtual environment.

**Windows**

Double-click **`build.bat`**. It builds `Music_Tagger_Z.exe` with PyInstaller, bundling `mutagen` and Pillow (Python 3.10+ is only needed on the machine that builds it), and creates Desktop and Start Menu shortcuts. The `.exe` runs on any Windows PC without Python.

**Straight from source (any OS)**

```bash
pip install mutagen pillow
python music_tagger_z.py
```

Pillow is optional: without it everything works, but the cover box and the hover preview can only show PNG and GIF covers.

> On Linux, Tk must be installed (`tk` on Arch/BigLinux, `python3-tk` on Debian/Ubuntu, `python3-tkinter` on Fedora). `build.sh` installs it for you if it is missing.

### Using it

1. **Load** a folder (*Browse...* then *Load folder*) or pick files with *Add files...*.
2. **Review** the list. Gold text means *guessed from the filename - check it*. Click a row to edit it in the panel below.
3. **Set the album** for everyone: type *Album* / *Album artist* and press *Apply to all*.
4. **Optionally set a cover:** *Choose image...*, select the rows and press *Apply to all selected*. Select a row to see its cover in the cover box, or just rest the mouse on a row to preview it.
5. **Save** with *Save all changes*. You are asked to confirm, then each file is written safely and marked **Saved**.

### Filename guessing examples

| Filename | Title | Artist(s) |
|---|---|---|
| `Luna Vega - Neon Skyline` | Neon Skyline | Luna Vega |
| `07. Luna Vega - Paper Planes` | Paper Planes | Luna Vega |
| `03 - Kite Runners feat. Mira - Golden Hour (Official Video)` | Golden Hour | Kite Runners; Mira |
| `Static_Bloom_-_Slow_Motion` | Slow Motion | Static Bloom |
| `Neon Skyline - Luna Vega` (pattern *Title - Artist*) | Neon Skyline | Luna Vega |
| `Midnight Radio` | Midnight Radio | *(empty - fill it in)* |

Details and every rule are in the [User Manual](USER_MANUAL.md#en-guessing).

### How your files are protected

For every file, in this order:

1. The file is copied to a hidden temporary file **in the same folder**.
2. The tags are written to the **copy** only.
3. The copy is verified: it must re-open, keep the same duration, sample rate, channels and cover art (a new cover you applied is read back and compared instead), contain exactly the tags you asked for and (MP3, FLAC, M4A) have **identical audio data**.
4. If backups are on, the original is copied to `_tag_backups/<date_time>/`.
5. Only now is the copy renamed over the original (atomic swap).

If anything fails - a full disk, a file locked by a player, an unexpected error - the original stays exactly as it was and the file is marked **Error** with the reason.

### Settings and command line

Settings (language, theme, pattern, last folder, options, cover image, **column order and widths**) are stored next to the program in `music_tagger_z_config_linux.ini` or `music_tagger_z_config_windows.ini`.

```text
python music_tagger_z.py                       # open the GUI
python music_tagger_z.py --version             # print the version
python music_tagger_z.py --extract-icons DIR   # write the built-in icon (.svg/.ico/.png) to DIR
```

### Project files

| File | Purpose |
|---|---|
| `music_tagger_z.py` | The whole program (tagging engine, GUI and built-in icon) |
| `build.sh` | Linux setup: installs `mutagen` and Pillow, menu entry, Desktop shortcut |
| `build.bat` | Windows build: `Music_Tagger_Z.exe`, Desktop and Start Menu shortcuts |
| `USER_MANUAL.md` | Complete user manual (EN + PT-BR) |

### Limitations

- Only the four fields above and the front cover image are edited - not track number, year, genre or file names.
- Cover images must be JPEG or PNG (up to 20 MB); WMA files cannot receive a cover.
- The cover box and the hover preview need Pillow for JPEG covers (PNG and GIF work without it).
- WAV, AIFF, raw AAC and APE files are not supported.
- ID3v2.3 cannot store several artists as separate values, so they are stored as `A/B` (the standard for v2.3). ID3v2.4, FLAC, Ogg, M4A and WMA keep them as separate values.

### Documentation

- [User Manual](USER_MANUAL.md) - every button, option and rule explained, plus troubleshooting.
- [Release notes](RELEASE_v1.0.md)

<sub>Made by Ium101</sub>

---

<a id="pt"></a>

## Português (BR)

### O que faz

O Music Tagger Z grava **Título**, **Artista(s)**, **Álbum** e **Artista do álbum** nos seus arquivos de música e também pode definir uma **imagem de capa** em vários arquivos de uma vez. A maioria dos arquivos já traz a informação no nome (`Artista - Título.mp3`), então o programa lê dali, mostra o que entendeu e deixa você corrigir o que errou **antes** de gravar um único byte.

### Recursos

- **Adivinha pelo nome do arquivo** - `Artista - Título`, `Título - Artista` (detectado automaticamente por lote), `01 - Artista - Título`, `Artista_-_Título`, convidados em `feat.`, lixo como `(Official Video)` e mais.
- **Revise antes de salvar** - os valores adivinhados aparecem em dourado. Edite, **troque** título/artista com um clique, **adivinhe de novo** ou **reverta**.
- **Vários arquivos de uma vez** - defina álbum e artista do álbum de uma pasta inteira de uma só vez.
- **Seguro por projeto** - as tags são gravadas em uma cópia temporária, verificadas e só então trocadas pelo original. O áudio é conferido para garantir que continua idêntico. Backup opcional de cada original.
- **O resto é preservado** - letras, número da faixa, ReplayGain e qualquer outra tag continuam como estão, e a capa existente só é trocada quando você aplica uma nova. Campos vazios nunca são gravados.
- **Subpastas** - marque *Incluir subpastas* e a lista é reescaneada sozinha.
- **Imagens de capa** - escolha um JPEG ou PNG e aplique como capa (frente) dos arquivos selecionados. Deixe o mouse parado sobre uma linha para **ver a capa** daquele arquivo (ou a nova, que ainda espera para ser gravada).
- **Uma lista que lembra o seu layout** - toque um arquivo pela própria linha, clique com o botão direito para mostrá-lo no gerenciador de arquivos, arraste linhas para reordenar, clique em um título para ordenar, arraste um título para mover a coluna e a borda dele para redimensionar. **A ordem e a largura das colunas ficam salvas** no arquivo `.ini`.
- **Bilíngue e com temas** - Inglês / Português do Brasil, tema escuro / claro, diálogos nativos do KDE.
- **Um arquivo, uma dependência** - `music_tagger_z.py` + [`mutagen`](https://mutagen.readthedocs.io/). O [Pillow](https://python-pillow.org/) é opcional e só serve para a prévia da capa.

### Formatos suportados

| Formato | Extensões | Verificação do áudio antes de substituir o arquivo |
|---|---|---|
| MP3 (ID3v2.3 / v2.4) | `.mp3` | Byte a byte (SHA-256 dos dados de áudio) |
| FLAC | `.flac` | Byte a byte (SHA-256 dos frames de áudio) |
| Áudio MPEG-4 | `.m4a`, `.mp4` | Byte a byte (SHA-256 dos dados de mídia) |
| Ogg Vorbis / Opus | `.ogg`, `.oga`, `.opus` | Duração, taxa de amostragem, canais e releitura das tags |
| Windows Media Audio | `.wma` | Duração, taxa de amostragem, canais e releitura das tags |

### Início rápido

**Linux (BigLinux / KDE e outras)**

```bash
git clone https://github.com/Ium101/Music-Tagger-Z.git
cd Music-Tagger-Z
chmod +x build.sh
./build.sh
```

O `build.sh` instala o `mutagen` (e o Pillow, opcional) para o seu usuário, cria uma entrada no menu de aplicativos e um atalho na Área de Trabalho, e não deixa mais nada na pasta. Sem compilar, sem ambiente virtual.

**Windows**

Dê dois cliques em **`build.bat`**. Ele gera o `Music_Tagger_Z.exe` com o PyInstaller, embutindo o `mutagen` e o Pillow (o Python 3.10+ só é necessário no computador que faz a compilação), e cria atalhos na Área de Trabalho e no Menu Iniciar. O `.exe` roda em qualquer PC com Windows, sem Python.

**Direto do código-fonte (qualquer sistema)**

```bash
pip install mutagen pillow
python music_tagger_z.py
```

O Pillow é opcional: sem ele tudo funciona, mas a prévia ao passar o mouse só mostra capas PNG e GIF.

> No Linux é preciso ter o Tk instalado (`tk` no Arch/BigLinux, `python3-tk` no Debian/Ubuntu, `python3-tkinter` no Fedora). O `build.sh` instala para você se estiver faltando.

### Como usar

1. **Carregue** uma pasta (*Procurar...* e depois *Carregar pasta*) ou escolha arquivos em *Adicionar arquivos...*.
2. **Revise** a lista. Texto dourado significa *adivinhado pelo nome do arquivo - confira*. Clique em uma linha para editá-la no painel abaixo.
3. **Defina o álbum** de todos: digite *Álbum* / *Artista do álbum* e use *Aplicar a todos*.
4. **Se quiser, defina uma capa:** *Escolher imagem...*, selecione as linhas e use *Aplicar a todos os selecionados*. Deixe o mouse parado sobre uma linha para ver a capa dela.
5. **Salve** com *Salvar todas as alterações*. O programa pede confirmação, grava cada arquivo com segurança e marca como **Salvo**.

### Exemplos de como o nome do arquivo é interpretado

| Nome do arquivo | Título | Artista(s) |
|---|---|---|
| `Luna Vega - Neon Skyline` | Neon Skyline | Luna Vega |
| `07. Luna Vega - Paper Planes` | Paper Planes | Luna Vega |
| `03 - Kite Runners feat. Mira - Golden Hour (Official Video)` | Golden Hour | Kite Runners; Mira |
| `Static_Bloom_-_Slow_Motion` | Slow Motion | Static Bloom |
| `Neon Skyline - Luna Vega` (padrão *Título - Artista*) | Neon Skyline | Luna Vega |
| `Midnight Radio` | Midnight Radio | *(vazio - preencha)* |

Todos os detalhes e regras estão no [Manual do Usuário](USER_MANUAL.md#pt-guessing).

### Como seus arquivos são protegidos

Para cada arquivo, nesta ordem:

1. O arquivo é copiado para um arquivo temporário oculto **na mesma pasta**.
2. As tags são gravadas somente na **cópia**.
3. A cópia é verificada: precisa abrir de novo, manter a mesma duração, taxa de amostragem, canais e capa (uma capa nova que você aplicou é relida e comparada), conter exatamente as tags pedidas e (MP3, FLAC, M4A) ter o **áudio idêntico**.
4. Se o backup estiver ligado, o original é copiado para `_tag_backups/<data_hora>/`.
5. Só então a cópia é renomeada por cima do original (troca atômica).

Se algo falhar - disco cheio, arquivo travado por um player, erro inesperado - o original continua exatamente como estava e o arquivo é marcado como **Erro** com o motivo.

### Configurações e linha de comando

As configurações (idioma, tema, padrão, última pasta, opções, imagem de capa, **ordem e largura das colunas**) ficam ao lado do programa em `music_tagger_z_config_linux.ini` ou `music_tagger_z_config_windows.ini`.

```text
python music_tagger_z.py                       # abre a interface
python music_tagger_z.py --version             # mostra a versão
python music_tagger_z.py --extract-icons DIR   # grava o ícone embutido (.svg/.ico/.png) em DIR
```

### Arquivos do projeto

| Arquivo | Função |
|---|---|
| `music_tagger_z.py` | O programa inteiro (motor de tags, interface e ícone embutido) |
| `build.sh` | Instalação no Linux: instala o `mutagen` e o Pillow, entrada no menu, atalho na Área de Trabalho |
| `build.bat` | Compilação no Windows: `Music_Tagger_Z.exe`, atalhos na Área de Trabalho e no Menu Iniciar |
| `USER_MANUAL.md` | Manual completo do usuário (EN + PT-BR) |

### Limitações

- Só os quatro campos acima e a imagem de capa (frente) são editados - não número da faixa, ano, gênero nem nomes de arquivo.
- As imagens de capa precisam ser JPEG ou PNG (até 20 MB); arquivos WMA não aceitam capa.
- A prévia ao passar o mouse precisa do Pillow para capas JPEG (PNG e GIF funcionam sem ele).
- Arquivos WAV, AIFF, AAC puro e APE não são suportados.
- O ID3v2.3 não consegue guardar vários artistas como valores separados, então eles são gravados como `A/B` (o padrão do v2.3). ID3v2.4, FLAC, Ogg, M4A e WMA guardam como valores separados.

### Documentação

- [Manual do Usuário](USER_MANUAL.md) - cada botão, opção e regra explicados, mais solução de problemas.
- [Notas da versão](RELEASE_v1.0.md)

<sub>Feito por Ium101</sub>

---

<div align="center"><sub><a href="#en">English</a> &nbsp;|&nbsp; <a href="#pt">Português (BR)</a> &nbsp;|&nbsp; <a href="#music-tagger-z">Top / Topo</a></sub></div>
