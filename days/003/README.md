# Day 3: Install Node.js

Playwright runs on Node.js. Today you install it and check that it works. It takes about five minutes.

Yesterday you typed `node -v`. If it printed `v22`, `v24` or `v26` at the start, you already have a version that
works. You can skip to step 5 to check npm, then you are done for today.

## 1. Open the right page

Node.js has one official home: **nodejs.org**. Type it in yourself, or use the links below. Skip search ads and
"free download" sites: they can hand you an old or changed copy.

| Your computer | Open this page | Click this |
|---|---|---|
| Windows | [nodejs.org/en/download](https://nodejs.org/en/download) | The green **Windows Installer (.msi)** button |
| Mac | [nodejs.org/en/download](https://nodejs.org/en/download) | The green **macOS Installer (.pkg)** button |
| Linux | [nodejs.org/en/download](https://nodejs.org/en/download) | Nothing to download: copy the **nvm** commands in the box |

It is the same page for everyone. It sees which computer you are on and picks it for you in the **for** box at the
top, then shows the right button under "Or get a prebuilt Node.js". If it picked the wrong one, change the **for**
box by hand.

Want the file straight away? These are the direct links for Node.js 26.15.1, from
[nodejs.org/dist/v26.15.1](https://nodejs.org/dist/v26.15.1/):

- Windows, most laptops (x64): [node-v26.15.1-x64.msi](https://nodejs.org/dist/v26.15.1/node-v26.15.1-x64.msi)
- Windows on an Arm laptop (Snapdragon, Surface Pro X): [node-v26.15.1-arm64.msi](https://nodejs.org/dist/v26.15.1/node-v26.15.1-arm64.msi)
- Mac, Apple chip or Intel: [node-v26.15.1.pkg](https://nodejs.org/dist/v26.15.1/node-v26.15.1.pkg)

## 2. Pick the version

On the download page, keep the **LTS** version. LTS means long-term support: it gets
fixes for years, so it is the safe pick for testing.

On 17 December 2026 the newest LTS is **Node.js 26.15.1**. Playwright works with Node.js 22, 24 or 26, so any of
those three is fine. If you are starting fresh, take 26.

| Version | Status today | Gets fixes until |
|---|---|---|
| Node.js 26 | LTS (newest) | 30 April 2029 |
| Node.js 24 | LTS | 30 April 2028 |
| Node.js 22 | LTS | 30 April 2027 |

Skip anything marked **Alpha** or **Current**. Those are for people who build Node itself, not for testers.

## 3. Install it

### Windows

1. On the download page, pick Windows and the **Windows Installer (.msi)**. Most laptops need the x64 one.
2. Open the file and click Next until it finishes. One screen, **Tools for Native Modules**, offers to install
   extra tools (and Chocolatey): leave that box unticked. Playwright does not need them.
3. Close any terminal you had open, then open a new one: **Terminal** from the Start menu (it opens PowerShell).
   A terminal only sees new programs when it starts.

### Mac

1. On the download page, pick macOS and the **macOS Installer (.pkg)**. The same file works on Apple chips and on
   Intel Macs.
2. Open the file and follow the steps.
3. Open a new Terminal window.

### Linux

The download page suggests **nvm**, a small tool that installs Node for you and lets you switch versions later.
These are the commands from nodejs.org:

```bash
# Download and install nvm:
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.42.0/install.sh | bash

# in lieu of restarting the shell
\. "$HOME/.nvm/nvm.sh"

# Download and install Node.js:
nvm install 26
```

nvm works on a Mac too, if you like the terminal more than an installer.

## 4. Check Node

Open a new terminal and type:

```bash
node -v
```

On our machine it prints:

```text
v26.15.1
```

You see a version that starts with `v22`, `v24` or `v26`: it worked.

## 5. Check npm

npm comes with Node. It is the tool that downloads Playwright on day 5. Check it is there:

```bash
npm -v
```

On our machine, with Node.js 26.15.1, it prints:

```text
11.21.3
```

Any number is fine. It just has to print one.

**Windows:** PowerShell may answer `npm.ps1 cannot be loaded because running scripts is disabled on this system`.
That is Windows' default safety setting, not a broken install. Type `npm.cmd -v` instead, or allow your own
scripts once and try again:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## 6. Run one line of JavaScript

One last check. This asks Node to run a tiny program and print the answer:

```bash
node -e "console.log('Node works. Version', process.version)"
```

On our machine it prints:

```text
Node works. Version v26.15.1
```

If you see that line, Node is ready for Playwright.

## If something goes wrong

| What you see | What to do |
|---|---|
| Windows: `'node' is not recognized as an internal or external command` | Close the terminal and open a new one. Still there? Restart the computer. |
| Mac: `zsh: command not found: node` | Close Terminal and open a new window. Still there? Install the .pkg again. |
| Windows: `npm.ps1 cannot be loaded because running scripts is disabled` | Type `npm.cmd -v`, or run the `Set-ExecutionPolicy` line from step 5. |
| An old number like `v18` or `v20` | Install the LTS version again. It replaces the old one. |
| Linux: `nvm: command not found` | Run the line that starts with `\.` again, or open a new terminal. |

## Your checklist

- I installed the LTS version of Node.js.
- `node -v` prints a version that starts with `v22`, `v24` or `v26`.
- `npm -v` prints a number.

Sources, all checked on 17 December 2026: versions and dates from [nodejs.org](https://nodejs.org/en/about/previous-releases)
and the Node.js release schedule ([github.com/nodejs/Release](https://github.com/nodejs/Release)); the nvm commands from
the nodejs.org download page; the installer files from [nodejs.org/dist/v26.15.1](https://nodejs.org/dist/v26.15.1/);
the Node versions Playwright supports from [playwright.dev](https://playwright.dev/docs/intro). The output above comes
from installing Node.js 26.15.1 on our Linux machine (arm64) and running each command. Windows' default script
policy and the npm.ps1 fix from Microsoft's [execution policy guide](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_execution_policies?view=powershell-5.1);
the installer screens from the Node.js installer source ([nodejs/node](https://github.com/nodejs/node/tree/main/tools/msvs/msi)).

## Next

Day 4: install VS Code and open its built-in terminal.
