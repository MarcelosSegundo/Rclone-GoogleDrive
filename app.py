import configparser
import json
import os
import shutil
import subprocess
import threading
import urllib.error
import urllib.request
import webbrowser
import tkinter as tk

from tkinter import ttk, filedialog, messagebox


APP_NAME = "Google Drive Backup"
RCLONE_REMOTE = "google_backup"


class GoogleDriveBackupApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("900x700")
        self.root.minsize(800, 600)

        self.rclone_path = None

        self.auth_process = None
        self.backup_process = None

        self.auth_cancelled = False
        self.backup_cancelled = False

        self.destination_type = tk.StringVar(value="local")
        
        self.source_type = tk.StringVar(value="google")
        self.source_shared = tk.BooleanVar(value=False)
        
        self.google_status = tk.StringVar(value="Não conectado")
        self.google_account = tk.StringVar(value="-")

        self.source_path = tk.StringVar()
        self.destination_path = tk.StringVar()

        self.create_interface()

        self.detect_rclone()

        # Verifica a autenticação depois que a interface estiver carregada.
        self.root.after(500, self.check_google_connection)

    # ==========================================================
    # INTERFACE
    # ==========================================================

    def create_interface(self):
        main = ttk.Frame(self.root, padding=15)
        main.pack(fill="both", expand=True)

        title = ttk.Label(
            main,
            text="Google Drive Backup",
            font=("Segoe UI", 18, "bold")
        )
        title.pack(anchor="w", pady=(0, 15))

        # ==========================================================
        # RCLONE
        # ==========================================================

        rclone_frame = ttk.LabelFrame(
            main,
            text="Rclone",
            padding=10
        )
        rclone_frame.pack(fill="x", pady=(0, 10))

        self.rclone_status = ttk.Label(
            rclone_frame,
            text="Verificando..."
        )
        self.rclone_status.grid(
            row=0,
            column=0,
            sticky="w",
            padx=5,
            pady=5
        )

        self.install_button = ttk.Button(
            rclone_frame,
            text="Instalar",
            command=self.install_rclone
        )
        self.install_button.grid(
            row=0,
            column=1,
            padx=5
        )

        self.update_button = ttk.Button(
            rclone_frame,
            text="Atualizar",
            command=self.update_rclone
        )
        self.update_button.grid(
            row=0,
            column=2,
            padx=5
        )

        self.uninstall_button = ttk.Button(
            rclone_frame,
            text="Desinstalar",
            command=self.uninstall_rclone
        )
        self.uninstall_button.grid(
            row=0,
            column=3,
            padx=5
        )

        # ==========================================================
        # GOOGLE
        # ==========================================================

        google_frame = ttk.LabelFrame(
            main,
            text="Conta Google",
            padding=10
        )
        google_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(
            google_frame,
            text="Status:"
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=5,
            pady=4
        )

        self.google_status_label = ttk.Label(
            google_frame,
            textvariable=self.google_status
        )
        self.google_status_label.grid(
            row=0,
            column=1,
            sticky="w",
            padx=5
        )

        ttk.Label(
            google_frame,
            text="Conta:"
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=5,
            pady=4
        )

        ttk.Label(
            google_frame,
            textvariable=self.google_account
        ).grid(
            row=1,
            column=1,
            sticky="w",
            padx=5
        )

        self.connect_button = ttk.Button(
            google_frame,
            text="Conectar Google",
            command=self.connect_google
        )
        self.connect_button.grid(
            row=0,
            column=2,
            rowspan=2,
            padx=5
        )

        self.cancel_login_button = ttk.Button(
            google_frame,
            text="Cancelar login",
            command=self.cancel_google_login,
            state="disabled"
        )
        self.cancel_login_button.grid(
            row=0,
            column=3,
            rowspan=2,
            padx=5
        )

        self.disconnect_button = ttk.Button(
            google_frame,
            text="Desconectar",
            command=self.disconnect_google,
            state="disabled"
        )
        self.disconnect_button.grid(
            row=0,
            column=4,
            rowspan=2,
            padx=5
        )

        # ==========================================================
        # ORIGEM
        # ==========================================================

        source_frame = ttk.LabelFrame(
            main,
            text="Origem",
            padding=10
        )
        source_frame.pack(
            fill="x",
            pady=(0, 10)
        )

        # Tipo da origem
        ttk.Radiobutton(
            source_frame,
            text="Computador",
            variable=self.source_type,
            value="local",
            command=self.change_source_type
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=5,
            pady=5
        )

        ttk.Radiobutton(
            source_frame,
            text="Google Drive",
            variable=self.source_type,
            value="google",
            command=self.change_source_type
        ).grid(
            row=0,
            column=1,
            sticky="w",
            padx=5,
            pady=5
        )

        # Checkbox para pastas compartilhadas
        self.source_shared_checkbox = ttk.Checkbutton(
            source_frame,
            text="Esta pasta é compartilhada comigo",
            variable=self.source_shared,
            command=self.load_source_folders
        )
        self.source_shared_checkbox.grid(
            row=1,
            column=0,
            columnspan=3,
            sticky="w",
            padx=5,
            pady=(0, 8)
        )

        ttk.Label(
            source_frame,
            text="Pasta:"
        ).grid(
            row=2,
            column=0,
            sticky="w",
            padx=5,
            pady=5
        )

        self.source_combo = ttk.Combobox(
            source_frame,
            textvariable=self.source_path,
            state="readonly",
            width=65
        )
        self.source_combo.grid(
            row=2,
            column=1,
            sticky="ew",
            padx=5,
            pady=5
        )

        self.source_button = ttk.Button(
            source_frame,
            text="Selecionar",
            command=self.select_source
        )
        self.source_button.grid(
            row=2,
            column=2,
            padx=5
        )

        source_frame.columnconfigure(
            1,
            weight=1
        )

        # ==========================================================
        # DESTINO
        # ==========================================================

        destination_frame = ttk.LabelFrame(
            main,
            text="Destino do backup",
            padding=10
        )
        destination_frame.pack(
            fill="x",
            pady=(0, 10)
        )

        ttk.Radiobutton(
            destination_frame,
            text="Computador",
            variable=self.destination_type,
            value="local",
            command=self.change_destination_type
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=5,
            pady=5
        )

        ttk.Radiobutton(
            destination_frame,
            text="Google Drive",
            variable=self.destination_type,
            value="google",
            command=self.change_destination_type
        ).grid(
            row=0,
            column=1,
            sticky="w",
            padx=5,
            pady=5
        )

        ttk.Label(
            destination_frame,
            text="Pasta:"
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=5,
            pady=5
        )

        self.destination_entry = ttk.Entry(
            destination_frame,
            textvariable=self.destination_path
        )
        self.destination_entry.grid(
            row=1,
            column=1,
            sticky="ew",
            padx=5,
            pady=5
        )

        self.destination_button = ttk.Button(
            destination_frame,
            text="Selecionar",
            command=self.select_destination
        )
        self.destination_button.grid(
            row=1,
            column=2,
            padx=5
        )

        destination_frame.columnconfigure(
            1,
            weight=1
        )

        # ==========================================================
        # BACKUP
        # ==========================================================

        action_frame = ttk.Frame(main)
        action_frame.pack(
            fill="x",
            pady=(5, 10)
        )

        self.start_button = ttk.Button(
            action_frame,
            text="Iniciar backup",
            command=self.start_backup
        )
        self.start_button.pack(
            side="left",
            padx=(0, 5)
        )

        self.cancel_backup_button = ttk.Button(
            action_frame,
            text="Cancelar backup",
            command=self.cancel_backup,
            state="disabled"
        )
        self.cancel_backup_button.pack(
            side="left"
        )

        # ==========================================================
        # PROGRESSO
        # ==========================================================

        progress_frame = ttk.LabelFrame(
            main,
            text="Progresso",
            padding=10
        )
        progress_frame.pack(
            fill="x",
            pady=(0, 10)
        )

        self.progress = ttk.Progressbar(
            progress_frame,
            mode="indeterminate"
        )
        self.progress.pack(
            fill="x",
            padx=5,
            pady=5
        )

        self.progress_label = ttk.Label(
            progress_frame,
            text="Aguardando..."
        )
        self.progress_label.pack(
            anchor="w",
            padx=5
        )

        # ==========================================================
        # LOG
        # ==========================================================

        log_frame = ttk.LabelFrame(
            main,
            text="Log",
            padding=10
        )
        log_frame.pack(
            fill="both",
            expand=True
        )

        self.log_text = tk.Text(
            log_frame,
            height=10,
            wrap="word",
            state="disabled"
        )
        self.log_text.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar = ttk.Scrollbar(
            log_frame,
            orient="vertical",
            command=self.log_text.yview
        )
        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.log_text.configure(
            yscrollcommand=scrollbar.set
        )

        # Estado inicial
        self.change_source_type()
        self.change_destination_type()

    # ==========================================================
    # RCLONE
    # ==========================================================
    def log(self, message):
        def update_log():
            try:
                self.log_text.configure(state="normal")

                self.log_text.insert(
                    "end",
                    f"{message}\n"
                )

                self.log_text.see("end")

                self.log_text.configure(
                    state="disabled"
                )
            except Exception:
                pass

        self.root.after(0, update_log)
        
    def detect_rclone(self):
        path = shutil.which("rclone")

        if path:
            self.rclone_path = path
            self.rclone_status.configure(
                text=f"Rclone encontrado: {path}"
            )
            return

        possible_paths = [
            os.path.expandvars(
                r"%USERPROFILE%\scoop\shims\rclone.exe"
            ),
            os.path.expandvars(
                r"%LOCALAPPDATA%\Microsoft\WinGet\Links\rclone.exe"
            ),
            r"C:\Program Files\rclone\rclone.exe",
            r"C:\Program Files (x86)\rclone\rclone.exe",
        ]

        for path in possible_paths:
            if os.path.isfile(path):
                self.rclone_path = path
                self.rclone_status.configure(
                    text=f"Rclone encontrado: {path}"
                )
                return

        try:
            result = subprocess.run(
                ["where", "rclone"],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode == 0:
                path = result.stdout.strip().splitlines()[0]

                if os.path.isfile(path):
                    self.rclone_path = path
                    self.rclone_status.configure(
                        text=f"Rclone encontrado: {path}"
                    )
                    return

        except Exception:
            pass

        self.rclone_path = None

        self.rclone_status.configure(
            text="Rclone não encontrado."
        )

    def refresh_rclone_detection(self, attempts=5):
        """
        Verifica novamente se o Rclone foi instalado ou removido.
        """

        self.detect_rclone()

        # Se ainda encontrou o Rclone, não precisamos continuar verificando.
        if self.rclone_path:
            return

        # Continua verificando por alguns segundos porque o Windows
        # pode demorar para atualizar o PATH após uma instalação/desinstalação.
        if attempts > 0:
            self.root.after(
                2000,
                lambda: self.refresh_rclone_detection(
                    attempts - 1
                )
            )

    def run_winget(
        self,
        arguments,
        success_message,
        action_name="Winget"
    ):
        def worker():
            try:
                self.log(
                    f"Executando: winget {' '.join(arguments)}"
                )

                process = subprocess.Popen(
                    ["winget"] + arguments,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    stdin=subprocess.PIPE,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    creationflags=subprocess.CREATE_NO_WINDOW
                )

                while True:
                    line = process.stdout.readline()

                    if not line:
                        if process.poll() is not None:
                            break

                        continue

                    line = line.rstrip()

                    if line:
                        self.log(line)

                return_code = process.wait()

                if return_code == 0:

                    self.log(success_message)

                    self.root.after(
                        3000,
                        self.refresh_rclone_detection
                    )

                else:

                    self.log(
                        f"{action_name} terminou com código {return_code}."
                    )

                    self.root.after(
                        0,
                        messagebox.showerror,
                        action_name,
                        (
                            "A operação não foi concluída.\n\n"
                            f"Código de saída: {return_code}"
                        )
                    )

            except FileNotFoundError:

                self.root.after(
                    0,
                    messagebox.showerror,
                    "Winget",
                    (
                        "O Windows Package Manager "
                        "(winget) não foi encontrado."
                    )
                )

            except Exception as error:

                error_message = str(error)

                self.log(
                    f"Erro no {action_name}: {error_message}"
                )

                self.root.after(
                    0,
                    messagebox.showerror,
                    "Erro",
                    error_message
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    def install_rclone(self):
        self.run_winget(
            [
                "install",
                "--id",
                "Rclone.Rclone",
                "-e"
            ],
            "Instalação do Rclone iniciada."
        )

    def update_rclone(self):
        self.run_winget(
            [
                "upgrade",
                "--id",
                "Rclone.Rclone",
                "-e"
            ],
            "Atualização do Rclone iniciada."
        )

    def uninstall_rclone(self):
        if not messagebox.askyesno(
            "Desinstalar Rclone",
            "Deseja realmente desinstalar o Rclone?"
        ):
            return

        # Cancela operações internas do programa
        self.auth_cancelled = True
        self.backup_cancelled = True

        if self.auth_process:
            self.terminate_process(
                self.auth_process
            )
            self.auth_process = None

        if self.backup_process:
            self.terminate_process(
                self.backup_process
            )
            self.backup_process = None

        # Garante que qualquer Rclone externo seja encerrado.
        try:
            subprocess.run(
                ["taskkill", "/F", "/IM", "rclone.exe", "/T"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
        except Exception:
            pass

        self.rclone_path = None

        self.rclone_status.configure(
            text="Desinstalando Rclone..."
        )

        self.run_winget(
            [
                "uninstall",
                "--id",
                "Rclone.Rclone",
                "-e",
                "--silent"
            ],
            "Rclone desinstalado com sucesso.",
            "Desinstalação do Rclone"
        )

    # ==========================================================
    # EXECUÇÃO DO RCLONE
    # ==========================================================

    def execute_rclone(self, arguments):
        if not self.rclone_path:
            self.detect_rclone()

        if not self.rclone_path:
            raise RuntimeError(
                "Rclone não está instalado."
            )

        return subprocess.Popen(
            [self.rclone_path] + arguments,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            stdin=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            creationflags=subprocess.CREATE_NO_WINDOW
        )

    # ==========================================================
    # GOOGLE AUTH
    # ==========================================================

    def check_google_connection(self):
        if not self.rclone_path:
            self.set_google_disconnected()
            return

        threading.Thread(
            target=self._check_google_connection_thread,
            daemon=True
        ).start()

    def _check_google_connection_thread(self):
        try:
            config_path = self.get_rclone_config_path()

            if not config_path or not os.path.exists(config_path):
                self.root.after(
                    0,
                    self.set_google_disconnected
                )
                return

            config = configparser.RawConfigParser()
            config.read(
                config_path,
                encoding="utf-8"
            )

            if RCLONE_REMOTE not in config:
                self.root.after(
                    0,
                    self.set_google_disconnected
                )
                return

            remote_type = config.get(
                RCLONE_REMOTE,
                "type",
                fallback=""
            )

            if remote_type != "drive":
                self.root.after(
                    0,
                    self.set_google_disconnected
                )
                return

            # Tenta acessar o Google Drive para validar o token.
            result = subprocess.run(
                [
                    self.rclone_path,
                    "about",
                    f"{RCLONE_REMOTE}:"
                ],
                capture_output=True,
                text=True,
                timeout=20
            )

            if result.returncode != 0:
                self.root.after(
                    0,
                    self.set_google_disconnected
                )
                return

            email = self.get_google_email(config_path)

            self.root.after(
                0,
                lambda: self.set_google_connected(email)
            )

        except Exception as error:
            self.log(
                f"Erro ao verificar conta Google: {error}"
            )

            self.root.after(
                0,
                self.set_google_disconnected
            )

    def connect_google(self):
        if not self.rclone_path:
            messagebox.showerror(
                "Rclone",
                "Instale o Rclone antes de conectar o Google."
            )
            return

        if self.auth_process is not None:
            if self.auth_process.poll() is None:
                messagebox.showwarning(
                    "Google Drive",
                    "Já existe uma autenticação em andamento."
                )
                return

            self.auth_process = None

        self.auth_cancelled = False

        self.google_status.set("Conectando...")
        self.google_account.set("-")

        self.connect_button.configure(
            state="disabled"
        )

        self.cancel_login_button.configure(
            state="normal"
        )

        self.disconnect_button.configure(
            state="disabled"
        )

        self.log(
            "Iniciando autenticação do Google..."
        )

        threading.Thread(
            target=self._connect_google_thread,
            daemon=True
        ).start()

    def _connect_google_thread(self):
        try:
            # Cria/configura o remote.
            # O scope "drive" é necessário porque o programa
            # também poderá gravar no Google Drive.
            create_command = [
                self.rclone_path,
                "config",
                "create",
                RCLONE_REMOTE,
                "drive",
                "scope",
                "drive"
            ]

            self.auth_process = subprocess.Popen(
                create_command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                creationflags=subprocess.CREATE_NO_WINDOW
            )

            output_lines = []

            while True:
                if self.auth_cancelled:
                    self.terminate_process(
                        self.auth_process
                    )

                    self.log(
                        "Login do Google cancelado."
                    )

                    return

                line = self.auth_process.stdout.readline()

                if not line:
                    if self.auth_process.poll() is not None:
                        break

                    continue

                line = line.rstrip()

                if line:
                    output_lines.append(line)
                    self.log(line)

                    # Se o Rclone solicitar configuração interativa,
                    # algumas versões podem perguntar sobre browser.
                    lower_line = line.lower()

                    if (
                        "use auto config" in lower_line
                        or "use web browser" in lower_line
                    ):
                        try:
                            self.auth_process.stdin.write(
                                "y\n"
                            )
                            self.auth_process.stdin.flush()
                        except Exception:
                            pass

            return_code = self.auth_process.wait()

            if self.auth_cancelled:
                return

            if return_code != 0:
                self.root.after(
                    0,
                    lambda: self.auth_failed(
                        "A autenticação não foi concluída."
                    )
                )
                return

            self.log(
                "Autenticação concluída."
            )

            config_path = self.get_rclone_config_path()

            email = self.get_google_email(
                config_path
            )

            self.root.after(
                0,
                lambda: self.set_google_connected(email)
            )

        except Exception as error:
            if not self.auth_cancelled:

                error_message = str(error)

                self.log(
                    f"Erro durante o login: {error_message}"
                )

                self.root.after(
                    0,
                    self.auth_failed,
                    error_message
                )

        finally:
            self.auth_process = None

    def cancel_google_login(self):
        if not self.auth_process:
            return

        self.auth_cancelled = True

        self.log(
            "Cancelando autenticação..."
        )

        self.terminate_process(
            self.auth_process
        )

        self.auth_process = None

        self.set_google_disconnected()

    def disconnect_google(self):
        if not self.rclone_path:
            return

        if not messagebox.askyesno(
            "Desconectar Google",
            "Deseja remover a conta Google deste programa?"
        ):
            return

        threading.Thread(
            target=self._disconnect_google_thread,
            daemon=True
        ).start()

    def _disconnect_google_thread(self):
        try:
            result = subprocess.run(
                [
                    self.rclone_path,
                    "config",
                    "delete",
                    RCLONE_REMOTE
                ],
                capture_output=True,
                text=True,
                timeout=15
            )

            if result.returncode == 0:
                self.log(
                    "Conta Google desconectada."
                )

                self.root.after(
                    0,
                    self.set_google_disconnected
                )

            else:
                error = (
                    result.stderr.strip()
                    or result.stdout.strip()
                    or "Erro desconhecido."
                )

                self.root.after(
                    0,
                    messagebox.showerror,
                    "Erro",
                    f"Não foi possível desconectar:\n\n{error}"
                )

        except Exception as error:
            error_message = str(error)

            self.root.after(
                0,
                messagebox.showerror,
                "Erro",
                error_message
            )

    def auth_failed(self, message):
        self.set_google_disconnected()

        messagebox.showerror(
            "Google",
            message
        )

    def set_google_connected(self, email=None):
        self.google_status.set(
            "Conectado"
        )

        self.google_account.set(
            email if email else "Conta conectada"
        )

        self.connect_button.configure(
            state="disabled"
        )

        self.cancel_login_button.configure(
            state="disabled"
        )

        self.disconnect_button.configure(
            state="normal"
        )

        self.log(
            "Conta Google conectada."
        )

        self.load_source_folders()

    def set_google_disconnected(self):
        self.google_status.set(
            "Não conectado"
        )

        self.google_account.set(
            "-"
        )

        self.connect_button.configure(
            state="normal"
        )

        self.cancel_login_button.configure(
            state="disabled"
        )

        self.disconnect_button.configure(
            state="disabled"
        )

        self.source_combo["values"] = []
        self.source_path.set("")

    # ==========================================================
    # GOOGLE ACCOUNT EMAIL
    # ==========================================================

    def get_rclone_config_path(self):
        try:
            result = subprocess.run(
                [
                    self.rclone_path,
                    "config",
                    "file"
                ],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode != 0:
                return None

            lines = result.stdout.strip().splitlines()

            for line in lines:
                line = line.strip()

                if line.lower().endswith(
                    ".conf"
                ):
                    return line

            return None

        except Exception:
            return None

    def get_google_email(self, config_path):
        """
        Tenta descobrir o e-mail da conta através do token OAuth.

        O Rclone não mantém necessariamente o e-mail como uma
        propriedade simples do remote. Por isso fazemos uma tentativa
        através do token e da API de informações da conta.
        """

        try:
            if not config_path:
                return None

            config = configparser.RawConfigParser()
            config.read(
                config_path,
                encoding="utf-8"
            )

            if RCLONE_REMOTE not in config:
                return None

            token_raw = config.get(
                RCLONE_REMOTE,
                "token",
                fallback=""
            )

            if not token_raw:
                return None

            token = json.loads(token_raw)

            access_token = token.get(
                "access_token"
            )

            if not access_token:
                return None

            request = urllib.request.Request(
                "https://www.googleapis.com/oauth2/v2/userinfo",
                headers={
                    "Authorization":
                    f"Bearer {access_token}"
                }
            )

            with urllib.request.urlopen(
                request,
                timeout=10
            ) as response:

                data = json.loads(
                    response.read().decode(
                        "utf-8"
                    )
                )

                return data.get("email")

        except (
            json.JSONDecodeError,
            urllib.error.URLError,
            urllib.error.HTTPError,
            OSError,
            Exception
        ):
            return None

    # ==========================================================
    # PASTAS DE ORIGEM
    # ==========================================================

    def load_source_folders(self):
        if self.source_type.get() != "google":
            return

        if self.google_status.get() != "Conectado":
            messagebox.showwarning(
                "Google Drive",
                "Conecte uma conta Google primeiro."
            )
            return

        shared = self.source_shared.get()

        threading.Thread(
            target=self._load_source_folders_thread,
            args=(shared,),
            daemon=True
        ).start()


    def select_source(self):
        source_type = self.source_type.get()

        if source_type == "local":
            path = filedialog.askdirectory(
                title="Selecione a pasta de origem"
            )

            if path:
                self.source_path.set(path)

        else:
            self.load_source_folders()
            
    def change_source_type(self):
        source_type = self.source_type.get()

        self.source_path.set("")

        if source_type == "local":
            self.source_shared_checkbox.configure(
                state="disabled"
            )

            self.source_combo.configure(
                state="normal"
            )

            self.source_button.configure(
                text="Selecionar"
            )

            self.log(
                "Origem local selecionada."
            )

        else:
            self.source_shared_checkbox.configure(
                state="normal"
            )

            self.source_combo.configure(
                state="readonly"
            )

            self.source_button.configure(
                text="Atualizar"
            )

            if self.google_status.get() == "Conectado":
                self.log(
                    "Origem Google Drive selecionada."
                )

                self.load_source_folders()

    def _load_source_folders_thread(self, shared):
        try:
            self.log(
                "Procurando pastas de origem..."
            )

            command = [
                self.rclone_path,
                "lsjson",
                f"{RCLONE_REMOTE}:",
                "--dirs-only"
            ]

            if shared:
                command.append(
                    "--drive-shared-with-me"
                )

                self.log(
                    "Procurando nas pastas compartilhadas..."
                )
            else:
                self.log(
                    "Procurando no Google Drive da conta..."
                )

            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30
            )

            if result.returncode != 0:
                error = (
                    result.stderr.strip()
                    or "Não foi possível listar as pastas."
                )

                self.log(
                    f"Erro: {error}"
                )

                return

            data = json.loads(
                result.stdout or "[]"
            )

            folders = []

            for item in data:
                path = item.get("Path")

                if path:
                    folders.append(path)

            folders.sort(
                key=lambda value: value.lower()
            )

            self.root.after(
                0,
                lambda: self.source_combo.configure(
                    values=folders
                )
            )

            if folders:
                self.root.after(
                    0,
                    lambda: self.source_path.set(
                        folders[0]
                    )
                )

            self.log(
                f"{len(folders)} pasta(s) encontrada(s)."
            )

        except Exception as error:
            self.log(
                f"Erro ao carregar origem: {error}"
            )

    # ==========================================================
    # DESTINO
    # ==========================================================

    def change_destination_type(self):
        destination_type = (
            self.destination_type.get()
        )

        if destination_type == "local":
            self.destination_button.configure(
                text="Selecionar"
            )

            self.destination_entry.configure(
                state="normal"
            )

            self.destination_path.set("")

        else:
            self.destination_button.configure(
                text="Selecionar pasta"
            )

            self.destination_entry.configure(
                state="normal"
            )

            self.destination_path.set("")

            if self.google_status.get() == "Conectado":
                self.log(
                    "Destino Google Drive selecionado."
                )

    def select_destination(self):
        destination_type = (
            self.destination_type.get()
        )

        if destination_type == "local":
            path = filedialog.askdirectory(
                title="Selecione a pasta de destino"
            )

            if path:
                self.destination_path.set(
                    path
                )

        else:
            self.select_google_destination()

    def select_google_destination(self):
        if self.google_status.get() != "Conectado":
            messagebox.showwarning(
                "Google Drive",
                "Conecte uma conta Google primeiro."
            )
            return

        threading.Thread(
            target=self._load_google_destination_folders,
            daemon=True
        ).start()

    def _load_google_destination_folders(self):
        try:
            self.log(
                "Carregando pastas disponíveis no Google Drive..."
            )

            result = subprocess.run(
                [
                    self.rclone_path,
                    "lsjson",
                    f"{RCLONE_REMOTE}:",
                    "--dirs-only"
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30
            )

            if result.returncode != 0:
                error = (
                    result.stderr.strip()
                    or "Não foi possível listar as pastas."
                )

                self.root.after(
                    0,
                    messagebox.showerror,
                    "Google Drive",
                    error
                )

                return

            data = json.loads(
                result.stdout or "[]"
            )

            folders = []

            for item in data:
                path = item.get("Path")

                if path:
                    folders.append(path)

            folders.sort(
                key=lambda value: value.lower()
            )

            self.log(
                f"{len(folders)} pasta(s) encontrada(s)."
            )

            self.root.after(
                0,
                self.show_destination_folder_dialog,
                folders
            )

        except Exception as error:
            error_message = str(error)

            self.log(
                f"Erro ao carregar destino Google: {error_message}"
            )

            self.root.after(
                0,
                messagebox.showerror,
                "Erro",
                error_message
            )

    def show_destination_folder_dialog(self, folders):
        dialog = tk.Toplevel(
            self.root
        )

        dialog.title(
            "Pasta de destino"
        )

        dialog.geometry(
            "500x400"
        )

        dialog.transient(
            self.root
        )

        ttk.Label(
            dialog,
            text="Selecione a pasta de destino:"
        ).pack(
            anchor="w",
            padx=15,
            pady=(15, 5)
        )

        frame = ttk.Frame(
            dialog
        )
        frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=5
        )

        listbox = tk.Listbox(
            frame
        )
        listbox.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=listbox.yview
        )
        scrollbar.pack(
            side="right",
            fill="y"
        )

        listbox.configure(
            yscrollcommand=scrollbar.set
        )

        for folder in folders:
            listbox.insert(
                "end",
                folder
            )

        buttons = ttk.Frame(
            dialog
        )
        buttons.pack(
            fill="x",
            padx=15,
            pady=15
        )

        def select():
            selection = listbox.curselection()

            if not selection:
                messagebox.showwarning(
                    "Pasta",
                    "Selecione uma pasta."
                )
                return

            selected = listbox.get(
                selection[0]
            )

            self.destination_path.set(
                selected
            )

            dialog.destroy()

        ttk.Button(
            buttons,
            text="Selecionar",
            command=select
        ).pack(
            side="right"
        )

        ttk.Button(
            buttons,
            text="Cancelar",
            command=dialog.destroy
        ).pack(
            side="right",
            padx=5
        )

    # ==========================================================
    # BACKUP
    # ==========================================================

    def start_backup(self):
        source_type = self.source_type.get()
        destination_type = self.destination_type.get()

        # Google só é necessário se a origem ou o destino for Google Drive.
        if (
            source_type == "google"
            or destination_type == "google"
        ):
            if self.google_status.get() != "Conectado":
                messagebox.showwarning(
                    "Google",
                    "Conecte uma conta Google primeiro."
                )
                return

        source = self.source_path.get().strip()

        if not source:
            messagebox.showwarning(
                "Origem",
                "Selecione uma pasta de origem."
            )
            return

        if source_type == "local":
            if not os.path.isdir(source):
                messagebox.showerror(
                    "Origem",
                    "A pasta de origem selecionada não existe ou não pode ser acessada."
                )
                return

        destination = self.destination_path.get().strip()

        if not destination:
            messagebox.showwarning(
                "Destino",
                "Selecione uma pasta de destino."
            )
            return

        if destination_type == "local":
            try:
                os.makedirs(
                    destination,
                    exist_ok=True
                )
            except Exception as error:
                messagebox.showerror(
                    "Destino",
                    f"Não foi possível acessar a pasta:\n\n{error}"
                )
                return

        self.backup_cancelled = False

        self.start_button.configure(
            state="disabled"
        )

        self.cancel_backup_button.configure(
            state="normal"
        )

        self.progress.start(10)

        self.progress_label.configure(
            text="Backup em andamento..."
        )

        threading.Thread(
            target=self._backup_thread,
            args=(
                source,
                destination,
                source_type,
                destination_type
            ),
            daemon=True
        ).start()

    def _backup_thread(
        self,
        source,
        destination,
        source_type,
        destination_type
    ):
        try:
            # ======================================================
            # ORIGEM
            # ======================================================

            if source_type == "local":
                source_remote = source
            else:
                source_remote = (
                    f"{RCLONE_REMOTE}:{source}"
                )

            # ======================================================
            # DESTINO
            # ======================================================

            if destination_type == "local":
                destination_remote = destination
            else:
                destination_remote = (
                    f"{RCLONE_REMOTE}:{destination}"
                )

            self.log(
                f"Origem: {source_remote}"
            )

            self.log(
                f"Destino: {destination_remote}"
            )

            # ======================================================
            # COMANDO RCLONE
            # ======================================================

            command = [
                "copy",
                source_remote,
                destination_remote,
                "--progress",
                "--stats",
                "2s",
                "--retries",
                "3",
                "--low-level-retries",
                "10"
            ]

            if source_type == "google" and self.source_shared.get():
                command.append(
                    "--drive-shared-with-me"
                )

            self.backup_process = self.execute_rclone(
                command
            )

            # ======================================================
            # ACOMPANHAR PROCESSO
            # ======================================================

            while True:

                if self.backup_cancelled:
                    self.terminate_process(
                        self.backup_process
                    )

                    self.log(
                        "Backup cancelado."
                    )

                    self.root.after(
                        0,
                        self.backup_finished,
                        False,
                        "Backup cancelado."
                    )

                    return

                line = self.backup_process.stdout.readline()

                if not line:
                    if self.backup_process.poll() is not None:
                        break

                    continue

                line = line.rstrip()

                if line:
                    self.log(line)

            # ======================================================
            # RESULTADO
            # ======================================================

            return_code = (
                self.backup_process.returncode
            )

            if return_code == 0:

                self.root.after(
                    0,
                    self.backup_finished,
                    True,
                    "Backup concluído."
                )

            else:

                self.root.after(
                    0,
                    self.backup_finished,
                    False,
                    "O backup terminou com erro."
                )

        except Exception as error:

            error_message = str(error)

            self.log(
                f"Erro no backup: {error_message}"
            )

            self.root.after(
                0,
                self.backup_finished,
                False,
                error_message
            )

        finally:
            self.backup_process = None

    def cancel_backup(self):
        if not self.backup_process:
            return

        self.backup_cancelled = True

        self.log(
            "Cancelando backup..."
        )

        self.terminate_process(
            self.backup_process
        )

    def backup_finished(
        self,
        success,
        message
    ):
        self.progress.stop()

        self.progress_label.configure(
            text=message
        )

        self.start_button.configure(
            state="normal"
        )

        self.cancel_backup_button.configure(
            state="disabled"
        )

        if success:
            messagebox.showinfo(
                "Backup",
                message
            )

    # ==========================================================
    # PROCESSOS
    # ==========================================================

    def terminate_process(self, process):
        if not process:
            return

        try:
            if process.poll() is None:
                process.terminate()

                try:
                    process.wait(
                        timeout=3
                    )
                except subprocess.TimeoutExpired:
                    process.kill()

        except Exception:
            pass


def main():
    root = tk.Tk()

    app = GoogleDriveBackupApp(
        root
    )

    root.mainloop()


if __name__ == "__main__":
    main()