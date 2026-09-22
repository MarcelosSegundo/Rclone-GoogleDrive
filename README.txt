GOOGLE DRIVE BACKUP
===================

Aplicativo gráfico para realizar cópias de arquivos entre o computador e o Google Drive utilizando o Rclone.

O programa foi desenvolvido para facilitar backups sem exigir que o usuário tenha conhecimento sobre comandos do Rclone.


FUNCIONALIDADES
===============

O aplicativo permite realizar cópias nos seguintes sentidos:

- Computador → Computador
- Computador → Google Drive
- Google Drive → Computador
- Google Drive → Google Drive

Também permite:

- Conectar uma conta Google pelo próprio aplicativo.
- Desconectar a conta Google.
- Instalar o Rclone automaticamente pelo Winget.
- Atualizar o Rclone.
- Desinstalar o Rclone.
- Selecionar pastas locais pelo explorador do Windows.
- Listar pastas do Google Drive.
- Listar pastas compartilhadas com o usuário.
- Cancelar um backup em andamento.
- Visualizar o progresso e os registros da operação.


REQUISITOS
==========

Sistema operacional:

- Windows 10 ou superior

Para executar o código-fonte:

- Python 3.10 ou superior
- Internet
- Windows Package Manager (Winget)

O Rclone não precisa ser instalado manualmente.

O próprio aplicativo pode instalar o Rclone utilizando o Winget.


ESTRUTURA DO PROJETO
====================

GoogleDriveBackup/
│
├── app.py
├── build.bat
└── README.txt


app.py
------

Código principal da aplicação.


build.bat
----------

Script utilizado para gerar o executável através do PyInstaller.


README.txt
----------

Documentação do projeto.


COMO EXECUTAR
==============

1. Instale o Python no Windows.

2. Abra a pasta do projeto.

3. Execute:

   python app.py

4. Na primeira utilização, clique em:

   "Instalar"

   na seção do Rclone.

5. Depois que o Rclone for instalado, clique em:

   "Conectar Google"

6. O navegador será aberto para realizar a autenticação da conta Google.

7. Após a autenticação, o aplicativo poderá acessar o Google Drive através do Rclone.


COMO REALIZAR UM BACKUP
=======================

1. Escolha o tipo de origem:

   - Computador
   - Google Drive

2. Selecione a pasta de origem.

3. Escolha o tipo de destino:

   - Computador
   - Google Drive

4. Selecione a pasta de destino.

5. Clique em:

   "Iniciar Backup"

6. O Rclone realizará a cópia dos arquivos.

O programa utiliza o comando "copy" do Rclone.

Isso significa que os arquivos existentes no destino não são apagados.


GOOGLE DRIVE COMPARTILHADO
==========================

Quando a origem for o Google Drive, existe a opção:

   "Esta pasta é compartilhada comigo"

Quando essa opção estiver ativada, o aplicativo procura as pastas que foram compartilhadas com a conta Google autenticada.

Isso permite, por exemplo:

   Google Drive de outra pessoa
             ↓
   Pasta compartilhada comigo
             ↓
   Meu Google Drive


GOOGLE DRIVE → GOOGLE DRIVE
===========================

É possível copiar uma pasta compartilhada diretamente para outra pasta do Google Drive.

Exemplo:

   Pasta compartilhada
          ↓
   Google Drive da conta conectada


Não é necessário baixar os arquivos para o computador antes de realizar a cópia.


CANCELAR BACKUP
===============

Durante uma operação, o botão:

   "Cancelar Backup"

fica disponível.

Ao cancelar, o aplicativo encerra o processo do Rclone responsável pela operação.


RCLONE
======

O aplicativo utiliza o Rclone como mecanismo de transferência de arquivos.

Site oficial:

https://rclone.org/


O aplicativo utiliza um remote chamado:

   google_backup

Esse remote é criado automaticamente durante a autenticação do Google.


AUTENTICAÇÃO GOOGLE
===================

A autenticação é realizada através do sistema OAuth do Google.

O aplicativo não solicita diretamente a senha da conta Google.

A autenticação ocorre no navegador.


AVISO SOBRE O CLIENT ID DO RCLONE
==================================

Por padrão, o Rclone pode utilizar um client_id compartilhado para acessar a API do Google Drive.

O Rclone atualmente informa que esse client_id compartilhado será descontinuado durante 2026.

Para uso contínuo, pode ser necessário configurar um client_id próprio no Rclone.

Documentação:

https://rclone.org/drive/#making-your-own-client-id


GERAR O EXECUTÁVEL
==================

Para gerar o executável do programa:

1. Abra o arquivo:

   build.bat

2. Execute o arquivo.

O script irá:

- Verificar se o Python está instalado.
- Instalar/atualizar o PyInstaller.
- Remover builds anteriores.
- Gerar o executável.

Após o processo, o executável estará em:

   dist\GoogleDriveBackup.exe


EXECUTÁVEL
==========

O executável gerado pode ser executado diretamente no Windows.

O Rclone não é incluído dentro do executável.

O aplicativo verifica se o Rclone está instalado e permite instalá-lo através do Winget.


SOLUÇÃO DE PROBLEMAS
====================

Rclone não encontrado
---------------------

Abra o aplicativo e clique em:

   Instalar

na seção do Rclone.

Se o problema continuar, verifique se o Winget está disponível no Windows.


Erro ao conectar ao Google
--------------------------

Verifique:

- Conexão com a Internet.
- Se o navegador abriu corretamente.
- Se outra autenticação do Rclone já está em andamento.
- Se existe algum processo rclone.exe preso em segundo plano.

Para encerrar processos antigos:

   taskkill /F /IM rclone.exe /T


Erro de porta durante autenticação
-----------------------------------

Se aparecer um erro semelhante a:

   bind: Only one usage of each socket address

pode existir outra autenticação do Rclone utilizando a porta OAuth.

Execute:

   taskkill /F /IM rclone.exe /T

e tente conectar novamente.


Backup demorando
----------------

O tempo da operação depende de:

- Quantidade de arquivos.
- Tamanho dos arquivos.
- Velocidade da Internet.
- Velocidade do Google Drive.
- Quantidade de arquivos na pasta.


SEGURANÇA
=========

O aplicativo utiliza o Rclone para autenticação e transferência dos arquivos.

As credenciais de autenticação são gerenciadas pelo próprio Rclone.

O aplicativo não solicita a senha da conta Google.


LICENÇA
=======

Este projeto é de uso conforme os termos definidos pelo desenvolvedor.

O Rclone é um software separado e possui sua própria licença.


DESENVOLVIMENTO
===============

Tecnologias utilizadas:

- Python
- Tkinter
- Rclone
- PyInstaller
- Windows Winget

O aplicativo possui interface gráfica para evitar a necessidade de utilização direta do terminal.


FLUXO DO APLICATIVO
===================

                    ┌─────────────────┐
                    │   Aplicativo    │
                    └────────┬────────┘
                             │
              ┌──────────────┴──────────────┐
              │                             │
       ┌──────▼──────┐               ┌──────▼──────┐
       │  Computador │               │ Google Drive│
       └──────┬──────┘               └──────┬──────┘
              │                             │
              └──────────────┬──────────────┘
                             │
                       ┌─────▼─────┐
                       │  Rclone   │
                       └─────┬─────┘
                             │
              ┌──────────────┴──────────────┐
              │                             │
       ┌──────▼──────┐               ┌──────▼──────┐
       │  Computador │               │ Google Drive│
       └─────────────┘               └─────────────┘


OBSERVAÇÃO
==========

Este aplicativo realiza cópias de arquivos.

Antes de utilizar o programa em dados importantes, recomenda-se testar o funcionamento com arquivos de teste e verificar o conteúdo do destino após a operação.