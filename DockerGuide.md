### A Simple Guide to Using Your Scientific Docker Image

This guide will walk you through building your Docker image, running it for both command-line and graphical (GUI) applications, and how to work with your local files from within the container.

#### Prerequisites

- **Docker Desktop** installed and running on your Mac, Windows, or Linux machine.
- Your project files, including the `Dockerfile.sci` and your Python scripts.

---

### Step 1: Build Your Docker Image

This is a one-time step (or whenever you change your `Dockerfile` or `requirements-sci.txt`). It packages your application and all its dependencies into a reusable image.

1.  Open a terminal or command prompt.
2.  Navigate to the root directory of your project (where your `Dockerfile.sci` is located).
3.  Run the build command:

    ```bash
    docker build -t wheelos/apollo-hk:sci -f Dockerfile.sci .
    ```

- `docker build`: The command to build an image.
- `-t wheelos/apollo-hk:sci`: Gives your image a memorable name (a "tag"), in this case, `wheelos/apollo-hk:sci`.
- `-f Dockerfile.sci`: Specifies which Dockerfile to use. (Use Dockerfile.pytorch for wheelos/apollo-hk:pytorch)
- `.`: Tells Docker to use the current directory as the "build context" (to find the files to copy).

---

### Step 2: Run a Container from Your Image

This is how you use your image. We'll cover two scenarios: a simple interactive session and running a full GUI application.

#### A) Running an Interactive Shell (for non-GUI tasks)

This is perfect for quick tests, debugging, or running scripts that don't produce any windows.

1.  Run the following command in your terminal:

    ```bash
    docker run --rm -it wheelos/apollo-hk:sci bash
    ```

- `docker run`: The command to start a container.
- `--rm`: Automatically removes the container when you exit, keeping your system clean.
- `-it`: Runs the container in **i**nteractive **t**erminal mode, so you can type commands.
- `wheelos/apollo-hk:sci`: The name of the image to use.(Use wheelos/apollo-hk:pytorch for p4 and p6)
- `bash`: The command to run inside the container (in this case, the `bash` shell).

You are now "inside" the container. You can navigate with `cd`, list files with `ls`, and run Python scripts. Type `exit` to leave.

#### B) Running a GUI Application (with X11 Forwarding)

To see windows created by Matplotlib or PyQt5, you must connect the container's display to your host computer's display. This requires a one-time setup and a special run command.

##### **One-Time Setup (Do this once per OS)**

- **macOS:**

  1.  Install XQuartz, the official X server for Mac: `brew install --cask xquartz`
  2.  Open the XQuartz application.
  3.  In the top menu, go to `XQuartz > Settings...`, click the "Security" tab, and **check "Allow connections from network clients"**.
  4.  Restart XQuartz.

- **Linux:**
  No setup is usually needed! Your system's X server is ready to go.

- **Windows:**
  1.  Use WSL with GUI support.
  ```bash
  export DISPLAY=$(ip route list default | awk '{print $3}'):0
  ```

##### **How to Run a GUI Application**

Before running the `docker run` command, you may need to authorize the connection.

1.  **Authorize Connection (macOS Only):** Each time you restart your Mac or XQuartz, you may need to run this command in your terminal to allow the container to connect to your display:

    ```bash
    xhost +127.0.0.1
    ```

2.  **Run the Container with Display Flags:**
    Use the command specific to your operating system to run bash.
    Replace wheelos/apollo-hk:sci with wheelos/apollo-hk:pytorch if you want to run project 4-trafficlight or 6-yield_pedes

    - **On Linux:**

      ```bash
      docker run --rm -it \
        -v /tmp/.X11-unix:/tmp/.X11-unix \
        -e DISPLAY=$DISPLAY \
        -v "$(pwd)":/app \
        wheelos/apollo-hk:sci bash
      ```

    - **On macOS:**

      ```bash
      docker run --rm -it \
        -e DISPLAY="host.docker.internal:0" \
        -v "$(pwd)":/app \
        wheelos/apollo-hk:sci bash
      ```

    - **On Windows:** (Replace `YOUR_HOST_IP` with your machine's local IP from `ipconfig`)
      ```bash
      docker run -it --rm \
        -v /tmp/.X11-unix:/tmp/.X11-unix \
        -v $(pwd):/app \
        -e DISPLAY=$DISPLAY \
        -e WAYLAND_DISPLAY=$WAYLAND_DISPLAY \
        -e XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR \
        wheelos/apollo-hk:sci bash
      ```

- `-e DISPLAY=...`: Sets the `DISPLAY` environment variable inside the container, telling it where to send the graphical output.
- `-v ...`: These are "volume mounts," explained in the next step.

---

### Step 3: Working with Your Local Files

To avoid rebuilding your image every time you change a single line of Python code, you can "mount" your local project directory into the container. **All the commands in the GUI section above already include this.**

The magic flag is `-v "$(pwd)":/app`:

- `-v`: The volume mount flag.
- `"$(pwd)"`: This is a command that gets the **p**resent **w**orking **d**irectory on your host machine.
- `:/app`: This maps it to the `/app` directory inside the container.

This creates a shared folder. You can **edit your Python scripts on your host machine** with your favorite editor (like VS Code), and the changes are instantly available inside the container. Just re-run the `docker run` command to execute your updated script.

### Cheatsheet

| Task                               | Command                                                                                                        |
| ---------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| **Build the Image**                | `docker build -t wheelos/apollo-hk:sci -f Dockerfile.sci .`                                                                  |
| **Run an Interactive Shell**       | `docker run --rm -it wheelos/apollo-hk:sci bash`                                                                             |
| **Run a GUI Script (Linux)**       | `docker run --rm -it -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix -v "$(pwd)":/app wheelos/apollo-hk:sci python ...` |
| **Run a GUI Script (macOS)**       | `docker run --rm -it -e DISPLAY="host.docker.internal:0" -v "$(pwd)":/app wheelos/apollo-hk:sci python ...`                  |
| **Authorize Display (macOS only)** | `xhost +127.0.0.1`                                                                                             |
