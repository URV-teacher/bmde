# Configuración del entorno de desarrollo bmde + git para sistemas Linux

Departamento de Ingeniería Informática y Matemáticas (DEIM), Universitat Rovira i Virgili (URV)

Este documento es la versión para Linux de los documentos *Configuración del entorno de desarrollo para Computadores y
ESO* y de los capítulos 1 y 2 de la *Guía rápida de git* de las asignaturas, que explican cómo hacerlo en Windows.

<!-- pdf-skip-start -->
!!! info "Versión en PDF"
    Este documento también se publica en PDF, actualizado con cada cambio:
    [configuracion-entorno-bmde-git-linux.pdf](https://github.com/URV-teacher/bmde/releases/download/docs/configuracion-entorno-bmde-git-linux.pdf).

<!-- pdf-skip-end -->

## Antes de empezar: cómo usar el entorno bmde en Linux

El entorno bmde y sus componentes se pueden usar en Linux de [muchas maneras](installation.md): con la herramienta de
línea de comandos `bmde`, con imágenes Docker, con un entorno de desarrollo completo dentro de Docker, etc.

**Para los estudiantes, recomendamos instalar los componentes en el propio ordenador** (los
[componentes del host](host_components_installation.md)). Se instalan las mismas herramientas y versiones que en el
entorno bmde de Windows (devkitARM r46, libnds, DeSmuME 0.9.11, Insight 7.3.50...), con las que funcionan los mismos
`Makefile` de las asignaturas (`make`, `make run`, `make debug`). De este modo, **el resto de la documentación de las
asignaturas sigue siendo válida**: solo hay que sustituir los pasos propios de Windows (las rutas `C:\URV\...`, la
consola MSYS, el Programmer's Notepad) por los equivalentes que se explican aquí.

Además, la herramienta `bmde` se puede instalar y configurar para que use estos mismos componentes y así aprovechar sus
funciones (git a través de la VPN sin escribir contraseñas, el depurador conectado al emulador automáticamente...),
pero este documento no lo explica: se describe en el [primer método de instalación](installation.md#1-the-bmde-cli).

### Sistemas soportados

* **El objetivo principal de esta guía es Ubuntu 24.04 LTS.** Los scripts de instalación también se prueban en Ubuntu
  26.04. Pueden funcionar en otras versiones de Ubuntu y en otras distribuciones basadas en Debian (Debian, Linux Mint,
  Pop!_OS...), pero no se prueban en ellas. Las distribuciones que no usan `apt` (Fedora, Arch, openSUSE...) no están
  soportadas por los scripts: en ellas se puede usar alguno de los [métodos con Docker](installation.md).
* Hace falta un procesador de 64 bits de Intel o AMD (x86_64): devkitARM r46 solo existe para esta arquitectura, de
  modo que no sirve para ordenadores con procesador ARM (por ejemplo, una máquina virtual en un Mac con chip M1...M4).
* Hace falta un usuario con permisos de administración (`sudo`), conexión a internet y unos 3 GB de espacio libre.
* También se puede usar una máquina virtual (por ejemplo, con VirtualBox) con Ubuntu 24.04.

## 1 Introducción al entorno bmde

### 1.1 Definición del entorno

El entorno *bmde* (*bare metal development environment*) reúne las herramientas para desarrollar programas en C y en
ensamblador de ARM que se ejecutan directamente sobre el hardware de la Nintendo DS (NDS), sin sistema operativo. En
Linux se instala dentro del directorio `/URV/bmde/`, con el mismo contenido que el `C:\URV\bmde\` de Windows:

| Windows (`C:\URV\bmde\`)  | Linux (`/URV/bmde/`)                                     | Uso                                                       |
|---------------------------|----------------------------------------------------------|-----------------------------------------------------------|
| `DeSmuME_0.9.11_dev\`     | `DeSmuME_0.9.11/`                                        | Emulador de la NDS, que permite ejecutar y depurar los programas |
| `devkitPro\devkitARM\`    | `devkitPro/devkitARM/`                                   | Herramientas GNU para compilar, ensamblar, enlazar y depurar para ARM (v5) |
| `devkitPro\` (libnds)     | `devkitPro/libnds/`, `devkitPro/examples/nds/`           | Librería de la NDS y proyectos de ejemplo                 |
| `devkitPro\insight\`      | `insight/`                                               | Depurador con interfaz gráfica, sobre gdb                 |
| `grit\`                   | `grit/`                                                  | Conversión de ficheros gráficos a ensamblador GAS         |
| `msys\`                   | (no hace falta)                                          | El terminal de Linux ya es un intérprete de comandos UNIX |
| `Programmer's Notepad\`   | `vscode/`                                                | Editor de código fuente (ver más abajo)                   |
| `Logisim\`                | (no se instala)                                          | Solo para Fonaments de Computadors                        |

Algunas diferencias respecto a Windows:

* **DeSmuME** se compila a partir del código fuente de la versión 0.9.11, con las opciones que necesitan las
  asignaturas: a diferencia de las versiones de DeSmuME que ofrecen las distribuciones de Linux, esta sí que permite
  depurar los programas con Insight y gdb. También se instalan los ficheros `DeSmuME.exe` y `DeSmuME_dev.exe`, que
  ejecutan el emulador, porque los `Makefile` de las asignaturas los usan.
* **Insight** es la misma versión que la de Windows (7.3.50), compilada a partir del mismo código fuente. También se
  instala `arm-eabi-gdb`, el depurador gdb de la misma versión para el terminal, y `gdb-multiarch`.
* **Programmer's Notepad** no existe para Linux. En su lugar se instala **Visual Studio Code** con una extensión que
  colorea la sintaxis del ensamblador GAS para ARM de las asignaturas. Los ficheros de proyecto `.pnproj` no se usan:
  en Visual Studio Code se abre directamente la carpeta del proyecto.
* También se instalan `dlditool` (para dar acceso al sistema de ficheros a los programas), git, el cliente de SSH y el
  cliente de la VPN de la URV (ver los capítulos [4](#4-instalacion-y-configuracion-de-git) y
  [5](#5-instalacion-y-configuracion-de-la-vpn)).

### 1.2 Instalación del entorno bmde

En Windows hay que descargar y descomprimir el fichero `bmde.zip`. En Linux, un script descarga e instala todos los
componentes:

1. Abrir un terminal (por ejemplo, con las teclas `Ctrl+Alt+T` en Ubuntu) e instalar git y curl:
    ```shell
    sudo apt update
    sudo apt install -y git curl
    ```
2. Instalar Docker, siguiendo los [requisitos previos](prerequisites.md#docker). Solo se usa durante la instalación de
   Insight, que se copia de su imagen Docker porque su código fuente, de 2011, ya no se puede compilar con las
   herramientas de Ubuntu 24.04 (ver el apartado de Insight de los
   [componentes del host](host_components_installation.md)). Si no se instala Docker, en el paso siguiente hay que
   indicar los componentes sin Insight.
3. Descargar el repositorio del entorno bmde y ejecutar su script de instalación **con el propio usuario, sin `sudo`**
   (el script pide la contraseña de `sudo` cuando la necesita):
    ```shell
    cd ~
    git clone https://github.com/URV-teacher/bmde
    bmde/scripts/install.sh
    ```
   Sin argumentos, instala todos los componentes. Para instalar solo algunos, se indican sus nombres (la lista se
   obtiene con `bmde/scripts/install.sh --list`); por ejemplo, todos menos Insight:
    ```shell
    bmde/scripts/install.sh devkitarm desmume dlditool grit git vpn vscode
    ```
   La instalación tarda unos minutos, sobre todo porque DeSmuME se compila a partir de su código fuente. Si falla (por
   ejemplo, por un corte de la conexión), se puede volver a ejecutar: lo que ya está instalado no se vuelve a instalar.
4. Cerrar la sesión del usuario y volver a entrar, para que se carguen las variables de entorno de los componentes
   (ver el apartado siguiente).

Los [componentes del host](host_components_installation.md) explican qué hace el script con cada componente, paso a
paso, y cómo probar cada uno.

### 1.3 Configuración del sistema

En Windows hay que modificar a mano el `Path` del sistema y crear las variables de entorno `DESMUME`, `DEVKITARM` y
`DEVKITPRO`. En Linux, el script de instalación ya lo hace: escribe la configuración de cada componente en un fichero
`/etc/profile.d/bmde-*.sh`, que se carga al iniciar la sesión. Las variables quedan así (sin el problema de la notación
de Windows `C:\...` frente a la notación UNIX `/c/...`, porque Linux solo usa la notación UNIX):

| Variable    | Valor                                                                           |
|-------------|---------------------------------------------------------------------------------|
| `DEVKITPRO` | `/URV/bmde/devkitPro`                                                           |
| `DEVKITARM` | `/URV/bmde/devkitPro/devkitARM`                                                 |
| `DESMUME`   | `/URV/bmde/DeSmuME_0.9.11`                                                      |
| `PATH`      | empieza por los directorios `bin` de devkitARM, DeSmuME, Insight, grit, etc.   |

Para cargar la configuración en un terminal abierto antes de la instalación, sin cerrar la sesión:

```shell
for f in /etc/profile.d/bmde-*.sh; do . "$f"; done
```

Además, la regla `make debug` de los `Makefile` de las asignaturas conecta el depurador con el emulador a través del
puerto 1000, y en Linux solo el administrador puede usar los puertos inferiores a 1024. Para que lo pueda usar
cualquier usuario, de forma permanente:

```shell
echo "net.ipv4.ip_unprivileged_port_start=1000" | sudo tee /etc/sysctl.d/60-bmde.conf
sudo sysctl --system
```

Por último, para usar en DeSmuME los controles y las opciones de visualización (HUD) del entorno de Windows:

```shell
desmume-ini2gtk /URV/bmde/DeSmuME_0.9.11/share/bmde/desmume.ini
```

### 1.4 Verificación de la instalación

En Windows, los scripts `checkFC` comprueban la instalación. En Linux, basta con comprobar que las variables de entorno
están definidas y que las herramientas responden:

```shell
echo "DEVKITPRO=$DEVKITPRO DEVKITARM=$DEVKITARM DESMUME=$DESMUME"
make --version | head -n 1
arm-none-eabi-gcc --version | head -n 1
ls "$DESMUME"
command -v arm-eabi-insight git openfortivpn connect_vpn.sh code
```

Si alguna variable aparece vacía, hay que volver a iniciar la sesión (o cargar la configuración como se indica en el
apartado anterior). Los [componentes del host](host_components_installation.md) tienen pruebas más completas para cada
componente, que terminan escribiendo `... OK` cuando funcionan.

## 2 Proyectos de ejemplo para Computadors

Los proyectos de los laboratorios de Computadors se publican en el fichero comprimido `Compus.zip` del espacio Moodle
de la asignatura, igual que para Windows. Se recomienda descomprimirlo dentro de un directorio `URV` de la carpeta
personal, que no contenga espacios ni caracteres no anglosajones (acentos, `ñ`, `ç`...) en su ruta:

```shell
sudo apt install -y unzip
mkdir -p ~/URV
unzip ~/Descargas/Compus.zip -d ~/URV
```

(El nombre de la carpeta de descargas depende del idioma del sistema: `~/Descargas`, `~/Baixades`, `~/Downloads`...)

Los `Makefile` de estos proyectos funcionan sin cambios: `make` compila el proyecto, `make run` lo ejecuta en DeSmuME y
`make debug` lo depura con DeSmuME e Insight. Para editar un proyecto, se abre su carpeta con Visual Studio Code (menú
*File > Open Folder...*, o desde el terminal con `code ~/URV/<carpeta del proyecto>`).

## 3 Ejemplo de compilación y ejecución de un proyecto

Como ejemplo, se usa el proyecto `hello_world` de los ejemplos de devkitPro, el mismo que en la guía de Windows. Los
ejemplos instalados pertenecen al administrador, de modo que primero hay que copiarlo a la carpeta personal:

```shell
mkdir -p ~/URV
cp -r "$DEVKITPRO/examples/nds/hello_world" ~/URV/
code ~/URV/hello_world
```

En el panel *Explorer* de Visual Studio Code, dentro de la carpeta `source`, se encuentra el fichero fuente
`main.cpp`, que se abre con un clic sobre su nombre.

Para generar el programa ejecutable hay que invocar el comando `make` en el directorio del proyecto, desde cualquier
terminal o desde el terminal integrado de Visual Studio Code (menú *Terminal > New Terminal*):

```shell
cd ~/URV/hello_world
make
```

Si la configuración del entorno es correcta, las herramientas de devkitARM generan el fichero ejecutable
`hello_world.elf`, y después `ndstool` lo transforma en el fichero `hello_world.nds`, que se puede cargar y ejecutar en
una NDS (real o emulada).

El `Makefile` de este proyecto no tiene la regla `run` (los de los proyectos de las asignaturas sí que la tienen), de
modo que para probarlo hay que abrir el fichero `hello_world.nds` con DeSmuME directamente:

```shell
desmume hello_world.nds
```

(También se puede iniciar DeSmuME y cargar el fichero con la opción *Open ROM* del menú *File*.)

El programa permite pulsar sobre un punto de la pantalla inferior de la NDS con el ratón, simulando una pulsación en la
pantalla táctil, y escribe por pantalla las coordenadas de la pulsación y el número de imágenes (*frames*) generadas
desde el inicio del programa.

En los proyectos de las asignaturas, `make debug` abre DeSmuME e Insight conectados. La primera vez, en el diálogo que
aparece al pulsar el botón *Run* de Insight, hay que elegir el *target* `Remote/TCP`, el *hostname* `localhost` y el
puerto `1000`.

## 4 Instalación y configuración de git

Equivale al capítulo 1 de la *Guía rápida de git*. El script de instalación ya instala git, la interfaz gráfica `gitk`
y el cliente de SSH (el componente `git`); si no se ha instalado con el script, se puede instalar con:

```shell
sudo apt install -y git gitk openssh-client
```

Los comandos de git se escriben en cualquier terminal de Linux (no hace falta el *Git Bash* de Windows). Antes de usar
repositorios git en un ordenador, hay que configurar las credenciales de usuario, cada persona con su propio nombre y
su dirección de correo electrónico:

```shell
git config --global user.name "Nombre Apellido"
git config --global user.email nombre.apellido@estudiants.urv.cat
```

Esta configuración solo se hace una vez en cada ordenador. En los ordenadores de los laboratorios, cuyo disco se
reinicia en cada sesión, hay que repetirla al inicio de cada sesión.

## 5 Instalación y configuración de la VPN

Equivale al capítulo 2 de la *Guía rápida de git*. Los repositorios git de las prácticas están en el servidor
`git.deim.urv.cat` del DEIM, que solo es accesible desde la red interna de la URV. Desde fuera de la universidad, hay
que conectarse antes a la VPN (*Virtual Private Network*) de la URV.

La URV ofrece el cliente FortiClient (ver el manual de la VPN para Linux de la URV, en el espacio Moodle de la
asignatura). El script de instalación instala en su lugar **openfortivpn**, un cliente libre compatible (el componente
`vpn`), con dos scripts que lo facilitan: `connect_vpn.sh`, que se conecta y espera a que la VPN funcione, y
`vpn_healthcheck.sh`, que comprueba si funciona.

Los datos de la conexión para los estudiantes son:

| Dato                   | Valor                                                   |
|------------------------|---------------------------------------------------------|
| Servidor (*gateway*)   | `accesremot.urv.cat`                                    |
| Puerto                 | `443`                                                   |
| *Realm*                | `ESTUDIANTS`                                            |
| Usuario                | el NIF con la letra, en mayúscula (`12345678-A`)        |
| Contraseña             | la contraseña de usuario de la URV                      |

openfortivpn también necesita la huella digital (*fingerprint*) del certificado del servidor de la VPN, porque el
servidor no envía la cadena completa de certificados y openfortivpn no lo podría validar. La huella cambia cuando la
URV renueva el certificado (normalmente una vez al año), de modo que se obtiene en el momento de conectarse con el
comando que aparece a continuación.

Para conectarse, en un terminal (que hay que dejar abierto mientras se use la VPN):

```shell
export VPN_HOST=accesremot.urv.cat VPN_PORT=443 VPN_REALM=ESTUDIANTS
export VPN_USERNAME=12345678-A
export VPN_CERT="$(echo | openssl s_client -connect accesremot.urv.cat:443 -servername accesremot.urv.cat 2> /dev/null \
  | openssl x509 -outform der | sha256sum | cut -d ' ' -f 1)"
read -rsp "Contraseña de la URV: " VPN_PASSWORD; echo; export VPN_PASSWORD
connect_vpn.sh
```

`connect_vpn.sh` pide la contraseña de `sudo` (openfortivpn necesita permisos de administrador), se conecta y, cuando la
VPN funciona (normalmente tarda un par de minutos), escribe `VPN validated`. La VPN se mantiene conectada hasta que se
pulsa `Ctrl+C` en ese terminal o se cierra.

Para comprobar desde otro terminal que la VPN funciona (es decir, que se puede acceder al servidor git):

```shell
vpn_healthcheck.sh -v
```

Con la VPN conectada (o desde la red de la URV), ya se puede clonar el repositorio de las prácticas, tal como explica
el capítulo 3 de la *Guía rápida de git*:

```shell
git clone 12345678-A@git.deim.urv.cat:comp_99
```

donde `12345678-A` se sustituye por el propio NIF y `comp_99` por el identificador del repositorio.

!!! warning "Cuidado con la contraseña"
    Si se escribe mal el usuario o la contraseña varias veces seguidas (en la VPN o en git), el servidor puede bloquear
    la dirección IP del ordenador durante 24 horas. Hay que escribir la letra del NIF en mayúscula.

Para no tener que escribir los datos de la conexión cada vez, se pueden añadir las dos primeras líneas `export`
anteriores (el servidor, el puerto, el *realm* y el usuario) al final del fichero `~/.bashrc`. La huella del
certificado y la contraseña se tienen que seguir obteniendo al conectarse.
