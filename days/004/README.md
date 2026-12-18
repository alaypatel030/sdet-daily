# Day 4: VS Code and the terminal

By the end of today you have an editor to write tests in, and a terminal inside it to run them. One window for
both. It takes about ten minutes.

Yesterday you installed Node.js and typed `node -v` in a terminal. Today that terminal moves inside your editor.

## 1. Get VS Code

VS Code is a free code editor from Microsoft. Playwright has an official extension for it, so it is the editor
this course uses.

Go to [code.visualstudio.com/download](https://code.visualstudio.com/download). On 18 December 2026 the newest
version is **VS Code 1.151**, released on 15 December 2026.

### Windows

1. Pick the **User Installer**. Most laptops need **x64**. A Windows laptop with an Arm chip needs **Arm64**.
2. Open the file and click Next until it finishes. The installer adds VS Code to your PATH, so a terminal can
   start it by name.
3. Close any terminal you had open. A terminal only sees new programs when it starts.

### Mac

1. Pick the **Universal** download. It works on Apple chips and on Intel Macs.
2. Open the `.dmg` file and drag **Visual Studio Code** into your **Applications** folder.
3. Open VS Code from Applications.

VS Code 1.151 needs macOS 15 or newer. On macOS 13 or 14, version 1.150 is the last one that installs. It works
for this course too.

### Linux

On Ubuntu or Debian, download the **.deb** file, then install it from a terminal in the folder where it
landed:

```bash
sudo apt install ./<file>.deb
```

Replace `<file>` with the name of the file you downloaded. Fedora and Red Hat use the `.rpm` file instead.

## 2. Open the terminal inside VS Code

The terminal you used yesterday also lives inside VS Code. Three ways to open it:

| How | What to press |
|---|---|
| Menu | **Terminal**, then **New Terminal** |
| Menu | **View**, then **Terminal** |
| Keyboard | ``Ctrl+` `` (on a US keyboard, the key above Tab). On a Mac it is ``Control+` `` too. |

A panel opens at the bottom of the window. That is a real terminal, the same one you used yesterday. Every command
from day 3 works in it.

## 3. Check it is the same terminal

Type the check from yesterday:

```bash
node -v
```

On our machine it prints:

```text
v24.22.2
```

Any version that starts with `v22`, `v24` or `v26` is fine. If you see one, VS Code's terminal finds Node.

## 4. Make a folder for the course

Every test you write in this course lives in one folder. Make it now, in the VS Code terminal:

```bash
mkdir playwright-course
cd playwright-course
```

`mkdir` makes a folder. `cd` moves the terminal into it.

## 5. Open the folder in VS Code

Still in the terminal, type:

```bash
code .
```

The dot means "this folder". VS Code opens the folder you are in. On the left you see it in the file list
(the Explorer). It is empty for now. On day 5, Playwright fills it.

**Mac only:** if you see `code: command not found`, open the Command Palette with **Cmd+Shift+P**, type
**Shell Command**, and pick **Install 'code' and optionally 'copilot' commands in PATH**. Then close the terminal
and open a new one.

## 6. Check the code command

One last check. This asks VS Code for its version:

```bash
code --version
```

On our machine it prints three lines: the version, a long build id, and the chip type.

```text
1.151.0
b0a88f1ae0e77a6c2f8c67a67ff4f514ab307a97
arm64
```

Your version may be newer, and the last line may say `x64`. Any version is fine. It just has to print one.

## If something goes wrong

| What you see | What to do |
|---|---|
| Windows: `code` is "not recognized" | Close every terminal, open a new one. Still there? Restart the computer. |
| Mac: `code: command not found` | Run the **Shell Command** step from section 5, then open a new terminal. |
| `node -v` works outside VS Code but not inside | Close VS Code fully and open it again. It only sees new programs when it starts. |
| The terminal panel is gone | Press ``Ctrl+` `` again. The same key opens and hides it. |

## Your checklist

- VS Code is installed and opens.
- ``Ctrl+` `` opens a terminal inside it.
- `node -v` works in that terminal.
- `code .` opens your `playwright-course` folder.

Sources, all checked on 18 December 2026: the version and release date from the VS Code release notes
([code.visualstudio.com/updates/v1_151](https://code.visualstudio.com/updates/v1_151)), which also say 1.150 is the
last release for macOS 13 and 14; the downloads from [code.visualstudio.com/download](https://code.visualstudio.com/download);
the install steps from the setup pages for [Windows](https://code.visualstudio.com/docs/setup/windows),
[macOS](https://code.visualstudio.com/docs/setup/mac) and [Linux](https://code.visualstudio.com/docs/setup/linux);
the terminal keys and menus from [Terminal basics](https://code.visualstudio.com/docs/terminal/basics); `code .` and
`code --version` from the [command line page](https://code.visualstudio.com/docs/editor/command-line). The output
above comes from running each command on our Linux machine (arm64) with VS Code 1.151.0 and Node.js 24.22.2.

## Next

Day 5: install Playwright with one command, and answer its four questions.
